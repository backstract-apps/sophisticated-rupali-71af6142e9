from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_products(
    request: Request,
    db: Session,
):

    query = db.query(models.Products)

    products_all = query.all()
    products_all = (
        [new_data.to_dict() for new_data in products_all]
        if products_all
        else products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_all": products_all},
    }
    return res


async def get_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    products_one = query.first()

    products_one = (
        (
            products_one.to_dict()
            if hasattr(products_one, "to_dict")
            else vars(products_one)
        )
        if products_one
        else products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_one": products_one},
    }
    return res


async def post_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostProducts,
):
    name: str = raw_data.name
    collection_type: str = raw_data.collection_type
    price: float = raw_data.price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    is_limited_edition: Union[int, float] = raw_data.is_limited_edition
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "price": price,
        "created_at_dt": created_at_dt,
        "stock_quantity": stock_quantity,
        "collection_type": collection_type,
        "is_limited_edition": is_limited_edition,
    }
    new_products = models.Products(**record_to_be_added)
    db.add(new_products)
    db.commit()
    db.refresh(new_products)
    products_inserted_record = new_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_inserted_record": products_inserted_record},
    }
    return res


async def put_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    collection_type: str = raw_data.collection_type
    price: float = raw_data.price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    is_limited_edition: Union[int, float] = raw_data.is_limited_edition
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))
    products_edited_record = query.first()

    if products_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "price": price,
            "created_at_dt": created_at_dt,
            "stock_quantity": stock_quantity,
            "collection_type": collection_type,
            "is_limited_edition": is_limited_edition,
        }.items():
            setattr(products_edited_record, key, value)

        db.commit()

        db.refresh(products_edited_record)

        products_edited_record = (
            products_edited_record.to_dict()
            if hasattr(products_edited_record, "to_dict")
            else vars(products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_edited_record": products_edited_record},
    }
    return res


async def delete_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        products_deleted = record_to_delete.to_dict()
    else:
        products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_deleted": products_deleted},
    }
    return res


async def get_product_images(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductImages)

    product_images_all = query.all()
    product_images_all = (
        [new_data.to_dict() for new_data in product_images_all]
        if product_images_all
        else product_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_all": product_images_all},
    }
    return res


async def get_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    product_images_one = query.first()

    product_images_one = (
        (
            product_images_one.to_dict()
            if hasattr(product_images_one, "to_dict")
            else vars(product_images_one)
        )
        if product_images_one
        else product_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_one": product_images_one},
    }
    return res


async def post_product_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductImages,
):
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    image_type: str = raw_data.image_type
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "image_type": image_type,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_product_images = models.ProductImages(**record_to_be_added)
    db.add(new_product_images)
    db.commit()
    db.refresh(new_product_images)
    product_images_inserted_record = new_product_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_inserted_record": product_images_inserted_record},
    }
    return res


async def put_product_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductImagesId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    image_type: str = raw_data.image_type
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))
    product_images_edited_record = query.first()

    if product_images_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "image_type": image_type,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(product_images_edited_record, key, value)

        db.commit()

        db.refresh(product_images_edited_record)

        product_images_edited_record = (
            product_images_edited_record.to_dict()
            if hasattr(product_images_edited_record, "to_dict")
            else vars(product_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_edited_record": product_images_edited_record},
    }
    return res


async def delete_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_images_deleted = record_to_delete.to_dict()
    else:
        product_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_deleted": product_images_deleted},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    rating: Union[int, float] = raw_data.rating
    review_text: str = raw_data.review_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "user_id": user_id,
        "product_id": product_id,
        "review_text": review_text,
        "created_at_dt": created_at_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    rating: Union[int, float] = raw_data.rating
    review_text: str = raw_data.review_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "user_id": user_id,
            "product_id": product_id,
            "review_text": review_text,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def get_technology_features(
    request: Request,
    db: Session,
):

    query = db.query(models.TechnologyFeatures)

    technology_features_all = query.all()
    technology_features_all = (
        [new_data.to_dict() for new_data in technology_features_all]
        if technology_features_all
        else technology_features_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"technology_features_all": technology_features_all},
    }
    return res


async def get_technology_features_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TechnologyFeatures)
    query = query.filter(and_(models.TechnologyFeatures.id == id))

    technology_features_one = query.first()

    technology_features_one = (
        (
            technology_features_one.to_dict()
            if hasattr(technology_features_one, "to_dict")
            else vars(technology_features_one)
        )
        if technology_features_one
        else technology_features_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"technology_features_one": technology_features_one},
    }
    return res


async def post_technology_features(
    request: Request,
    db: Session,
    raw_data: schemas.PostTechnologyFeatures,
):
    feature_name: str = raw_data.feature_name
    short_descriptor: str = raw_data.short_descriptor
    icon_reference: str = raw_data.icon_reference
    data_metric: str = raw_data.data_metric
    section_colour_hex: str = raw_data.section_colour_hex
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "data_metric": data_metric,
        "feature_name": feature_name,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "icon_reference": icon_reference,
        "short_descriptor": short_descriptor,
        "section_colour_hex": section_colour_hex,
    }
    new_technology_features = models.TechnologyFeatures(**record_to_be_added)
    db.add(new_technology_features)
    db.commit()
    db.refresh(new_technology_features)
    technology_features_inserted_record = new_technology_features.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "technology_features_inserted_record": technology_features_inserted_record
        },
    }
    return res


async def put_technology_features_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTechnologyFeaturesId,
):
    id: str = raw_data.id
    feature_name: str = raw_data.feature_name
    short_descriptor: str = raw_data.short_descriptor
    icon_reference: str = raw_data.icon_reference
    data_metric: str = raw_data.data_metric
    section_colour_hex: str = raw_data.section_colour_hex
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TechnologyFeatures)
    query = query.filter(and_(models.TechnologyFeatures.id == id))
    technology_features_edited_record = query.first()

    if technology_features_edited_record:
        for key, value in {
            "id": id,
            "data_metric": data_metric,
            "feature_name": feature_name,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "icon_reference": icon_reference,
            "short_descriptor": short_descriptor,
            "section_colour_hex": section_colour_hex,
        }.items():
            setattr(technology_features_edited_record, key, value)

        db.commit()

        db.refresh(technology_features_edited_record)

        technology_features_edited_record = (
            technology_features_edited_record.to_dict()
            if hasattr(technology_features_edited_record, "to_dict")
            else vars(technology_features_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "technology_features_edited_record": technology_features_edited_record
        },
    }
    return res


async def get_product_feature_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductFeatureTags)

    product_feature_tags_all = query.all()
    product_feature_tags_all = (
        [new_data.to_dict() for new_data in product_feature_tags_all]
        if product_feature_tags_all
        else product_feature_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_feature_tags_all": product_feature_tags_all},
    }
    return res


async def get_product_feature_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductFeatureTags)
    query = query.filter(and_(models.ProductFeatureTags.id == id))

    product_feature_tags_one = query.first()

    product_feature_tags_one = (
        (
            product_feature_tags_one.to_dict()
            if hasattr(product_feature_tags_one, "to_dict")
            else vars(product_feature_tags_one)
        )
        if product_feature_tags_one
        else product_feature_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_feature_tags_one": product_feature_tags_one},
    }
    return res


async def post_product_feature_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductFeatureTags,
):
    product_id: Union[int, float] = raw_data.product_id
    tag_name: str = raw_data.tag_name
    tag_colour: str = raw_data.tag_colour

    record_to_be_added = {
        "tag_name": tag_name,
        "product_id": product_id,
        "tag_colour": tag_colour,
    }
    new_product_feature_tags = models.ProductFeatureTags(**record_to_be_added)
    db.add(new_product_feature_tags)
    db.commit()
    db.refresh(new_product_feature_tags)
    product_feature_tags_inserted_record = new_product_feature_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_feature_tags_inserted_record": product_feature_tags_inserted_record
        },
    }
    return res


async def put_product_feature_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductFeatureTagsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    tag_name: str = raw_data.tag_name
    tag_colour: str = raw_data.tag_colour

    query = db.query(models.ProductFeatureTags)
    query = query.filter(and_(models.ProductFeatureTags.id == id))
    product_feature_tags_edited_record = query.first()

    if product_feature_tags_edited_record:
        for key, value in {
            "id": id,
            "tag_name": tag_name,
            "product_id": product_id,
            "tag_colour": tag_colour,
        }.items():
            setattr(product_feature_tags_edited_record, key, value)

        db.commit()

        db.refresh(product_feature_tags_edited_record)

        product_feature_tags_edited_record = (
            product_feature_tags_edited_record.to_dict()
            if hasattr(product_feature_tags_edited_record, "to_dict")
            else vars(product_feature_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_feature_tags_edited_record": product_feature_tags_edited_record
        },
    }
    return res


async def get_testimonials(
    request: Request,
    db: Session,
):

    query = db.query(models.Testimonials)

    testimonials_all = query.all()
    testimonials_all = (
        [new_data.to_dict() for new_data in testimonials_all]
        if testimonials_all
        else testimonials_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"testimonials_all": testimonials_all},
    }
    return res


async def get_testimonials_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Testimonials)
    query = query.filter(and_(models.Testimonials.id == id))

    testimonials_one = query.first()

    testimonials_one = (
        (
            testimonials_one.to_dict()
            if hasattr(testimonials_one, "to_dict")
            else vars(testimonials_one)
        )
        if testimonials_one
        else testimonials_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"testimonials_one": testimonials_one},
    }
    return res


async def post_testimonials(
    request: Request,
    db: Session,
    raw_data: schemas.PostTestimonials,
):
    reviewer_name: str = raw_data.reviewer_name
    reviewer_city: str = raw_data.reviewer_city
    star_rating: Union[int, float] = raw_data.star_rating
    review_text: str = raw_data.review_text
    product_id: Union[int, float] = raw_data.product_id
    photo_url: str = raw_data.photo_url
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "photo_url": photo_url,
        "product_id": product_id,
        "is_featured": is_featured,
        "review_text": review_text,
        "star_rating": star_rating,
        "created_at_dt": created_at_dt,
        "reviewer_city": reviewer_city,
        "reviewer_name": reviewer_name,
    }
    new_testimonials = models.Testimonials(**record_to_be_added)
    db.add(new_testimonials)
    db.commit()
    db.refresh(new_testimonials)
    testimonials_inserted_record = new_testimonials.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"testimonials_inserted_record": testimonials_inserted_record},
    }
    return res


async def put_testimonials_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTestimonialsId,
):
    id: str = raw_data.id
    reviewer_name: str = raw_data.reviewer_name
    reviewer_city: str = raw_data.reviewer_city
    star_rating: Union[int, float] = raw_data.star_rating
    review_text: str = raw_data.review_text
    product_id: Union[int, float] = raw_data.product_id
    photo_url: str = raw_data.photo_url
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Testimonials)
    query = query.filter(and_(models.Testimonials.id == id))
    testimonials_edited_record = query.first()

    if testimonials_edited_record:
        for key, value in {
            "id": id,
            "photo_url": photo_url,
            "product_id": product_id,
            "is_featured": is_featured,
            "review_text": review_text,
            "star_rating": star_rating,
            "created_at_dt": created_at_dt,
            "reviewer_city": reviewer_city,
            "reviewer_name": reviewer_name,
        }.items():
            setattr(testimonials_edited_record, key, value)

        db.commit()

        db.refresh(testimonials_edited_record)

        testimonials_edited_record = (
            testimonials_edited_record.to_dict()
            if hasattr(testimonials_edited_record, "to_dict")
            else vars(testimonials_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"testimonials_edited_record": testimonials_edited_record},
    }
    return res


async def get_product_sizes(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductSizes)

    product_sizes_all = query.all()
    product_sizes_all = (
        [new_data.to_dict() for new_data in product_sizes_all]
        if product_sizes_all
        else product_sizes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_sizes_all": product_sizes_all},
    }
    return res


async def get_product_sizes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductSizes)
    query = query.filter(and_(models.ProductSizes.id == id))

    product_sizes_one = query.first()

    product_sizes_one = (
        (
            product_sizes_one.to_dict()
            if hasattr(product_sizes_one, "to_dict")
            else vars(product_sizes_one)
        )
        if product_sizes_one
        else product_sizes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_sizes_one": product_sizes_one},
    }
    return res


async def post_product_sizes(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductSizes,
):
    product_id: Union[int, float] = raw_data.product_id
    size_india: str = raw_data.size_india
    size_eu: str = raw_data.size_eu
    size_uk: str = raw_data.size_uk
    size_us: str = raw_data.size_us
    stock_quantity: Union[int, float] = raw_data.stock_quantity

    record_to_be_added = {
        "size_eu": size_eu,
        "size_uk": size_uk,
        "size_us": size_us,
        "product_id": product_id,
        "size_india": size_india,
        "stock_quantity": stock_quantity,
    }
    new_product_sizes = models.ProductSizes(**record_to_be_added)
    db.add(new_product_sizes)
    db.commit()
    db.refresh(new_product_sizes)
    product_sizes_inserted_record = new_product_sizes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_sizes_inserted_record": product_sizes_inserted_record},
    }
    return res


async def put_product_sizes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductSizesId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    size_india: str = raw_data.size_india
    size_eu: str = raw_data.size_eu
    size_uk: str = raw_data.size_uk
    size_us: str = raw_data.size_us
    stock_quantity: Union[int, float] = raw_data.stock_quantity

    query = db.query(models.ProductSizes)
    query = query.filter(and_(models.ProductSizes.id == id))
    product_sizes_edited_record = query.first()

    if product_sizes_edited_record:
        for key, value in {
            "id": id,
            "size_eu": size_eu,
            "size_uk": size_uk,
            "size_us": size_us,
            "product_id": product_id,
            "size_india": size_india,
            "stock_quantity": stock_quantity,
        }.items():
            setattr(product_sizes_edited_record, key, value)

        db.commit()

        db.refresh(product_sizes_edited_record)

        product_sizes_edited_record = (
            product_sizes_edited_record.to_dict()
            if hasattr(product_sizes_edited_record, "to_dict")
            else vars(product_sizes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_sizes_edited_record": product_sizes_edited_record},
    }
    return res


async def delete_product_sizes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductSizes)
    query = query.filter(and_(models.ProductSizes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_sizes_deleted = record_to_delete.to_dict()
    else:
        product_sizes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_sizes_deleted": product_sizes_deleted},
    }
    return res


async def get_wishlists(
    request: Request,
    db: Session,
):

    query = db.query(models.Wishlists)

    wishlists_all = query.all()
    wishlists_all = (
        [new_data.to_dict() for new_data in wishlists_all]
        if wishlists_all
        else wishlists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_all": wishlists_all},
    }
    return res


async def get_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))

    wishlists_one = query.first()

    wishlists_one = (
        (
            wishlists_one.to_dict()
            if hasattr(wishlists_one, "to_dict")
            else vars(wishlists_one)
        )
        if wishlists_one
        else wishlists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_one": wishlists_one},
    }
    return res


async def post_wishlists(
    request: Request,
    db: Session,
    raw_data: schemas.PostWishlists,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
    }
    new_wishlists = models.Wishlists(**record_to_be_added)
    db.add(new_wishlists)
    db.commit()
    db.refresh(new_wishlists)
    wishlists_inserted_record = new_wishlists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_inserted_record": wishlists_inserted_record},
    }
    return res


async def delete_testimonials_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Testimonials)
    query = query.filter(and_(models.Testimonials.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        testimonials_deleted = record_to_delete.to_dict()
    else:
        testimonials_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"testimonials_deleted": testimonials_deleted},
    }
    return res


async def get_cart_items(
    request: Request,
    db: Session,
):

    query = db.query(models.CartItems)

    cart_items_all = query.all()
    cart_items_all = (
        [new_data.to_dict() for new_data in cart_items_all]
        if cart_items_all
        else cart_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_all": cart_items_all},
    }
    return res


async def get_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))

    cart_items_one = query.first()

    cart_items_one = (
        (
            cart_items_one.to_dict()
            if hasattr(cart_items_one, "to_dict")
            else vars(cart_items_one)
        )
        if cart_items_one
        else cart_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_one": cart_items_one},
    }
    return res


async def post_cart_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostCartItems,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    size: str = raw_data.size
    colour_variant_id: Union[int, float] = raw_data.colour_variant_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "size": size,
        "user_id": user_id,
        "quantity": quantity,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "colour_variant_id": colour_variant_id,
    }
    new_cart_items = models.CartItems(**record_to_be_added)
    db.add(new_cart_items)
    db.commit()
    db.refresh(new_cart_items)
    cart_items_inserted_record = new_cart_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_inserted_record": cart_items_inserted_record},
    }
    return res


async def put_cart_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCartItemsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    size: str = raw_data.size
    colour_variant_id: Union[int, float] = raw_data.colour_variant_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))
    cart_items_edited_record = query.first()

    if cart_items_edited_record:
        for key, value in {
            "id": id,
            "size": size,
            "user_id": user_id,
            "quantity": quantity,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "colour_variant_id": colour_variant_id,
        }.items():
            setattr(cart_items_edited_record, key, value)

        db.commit()

        db.refresh(cart_items_edited_record)

        cart_items_edited_record = (
            cart_items_edited_record.to_dict()
            if hasattr(cart_items_edited_record, "to_dict")
            else vars(cart_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_edited_record": cart_items_edited_record},
    }
    return res


async def delete_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cart_items_deleted = record_to_delete.to_dict()
    else:
        cart_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_deleted": cart_items_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_arch_support_product_recommendations(
    request: Request,
    db: Session,
):

    query = db.query(models.ArchSupportProductRecommendations)

    arch_support_product_recommendations_all = query.all()
    arch_support_product_recommendations_all = (
        [new_data.to_dict() for new_data in arch_support_product_recommendations_all]
        if arch_support_product_recommendations_all
        else arch_support_product_recommendations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "arch_support_product_recommendations_all": arch_support_product_recommendations_all
        },
    }
    return res


async def get_arch_support_product_recommendations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ArchSupportProductRecommendations)
    query = query.filter(and_(models.ArchSupportProductRecommendations.id == id))

    arch_support_product_recommendations_one = query.first()

    arch_support_product_recommendations_one = (
        (
            arch_support_product_recommendations_one.to_dict()
            if hasattr(arch_support_product_recommendations_one, "to_dict")
            else vars(arch_support_product_recommendations_one)
        )
        if arch_support_product_recommendations_one
        else arch_support_product_recommendations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "arch_support_product_recommendations_one": arch_support_product_recommendations_one
        },
    }
    return res


async def post_arch_support_product_recommendations(
    request: Request,
    db: Session,
    raw_data: schemas.PostArchSupportProductRecommendations,
):
    arch_support_profile_id: Union[int, float] = raw_data.arch_support_profile_id
    product_id: Union[int, float] = raw_data.product_id
    recommendation_note: str = raw_data.recommendation_note
    display_order: Union[int, float] = raw_data.display_order

    record_to_be_added = {
        "product_id": product_id,
        "display_order": display_order,
        "recommendation_note": recommendation_note,
        "arch_support_profile_id": arch_support_profile_id,
    }
    new_arch_support_product_recommendations = models.ArchSupportProductRecommendations(
        **record_to_be_added
    )
    db.add(new_arch_support_product_recommendations)
    db.commit()
    db.refresh(new_arch_support_product_recommendations)
    arch_support_product_recommendations_inserted_record = (
        new_arch_support_product_recommendations.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "arch_support_product_recommendations_inserted_record": arch_support_product_recommendations_inserted_record
        },
    }
    return res


async def put_arch_support_product_recommendations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutArchSupportProductRecommendationsId,
):
    id: str = raw_data.id
    arch_support_profile_id: Union[int, float] = raw_data.arch_support_profile_id
    product_id: Union[int, float] = raw_data.product_id
    recommendation_note: str = raw_data.recommendation_note
    display_order: Union[int, float] = raw_data.display_order

    query = db.query(models.ArchSupportProductRecommendations)
    query = query.filter(and_(models.ArchSupportProductRecommendations.id == id))
    arch_support_product_recommendations_edited_record = query.first()

    if arch_support_product_recommendations_edited_record:
        for key, value in {
            "id": id,
            "product_id": product_id,
            "display_order": display_order,
            "recommendation_note": recommendation_note,
            "arch_support_profile_id": arch_support_profile_id,
        }.items():
            setattr(arch_support_product_recommendations_edited_record, key, value)

        db.commit()

        db.refresh(arch_support_product_recommendations_edited_record)

        arch_support_product_recommendations_edited_record = (
            arch_support_product_recommendations_edited_record.to_dict()
            if hasattr(arch_support_product_recommendations_edited_record, "to_dict")
            else vars(arch_support_product_recommendations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "arch_support_product_recommendations_edited_record": arch_support_product_recommendations_edited_record
        },
    }
    return res


async def delete_arch_support_product_recommendations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ArchSupportProductRecommendations)
    query = query.filter(and_(models.ArchSupportProductRecommendations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        arch_support_product_recommendations_deleted = record_to_delete.to_dict()
    else:
        arch_support_product_recommendations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "arch_support_product_recommendations_deleted": arch_support_product_recommendations_deleted
        },
    }
    return res


async def get_brand_story_sections(
    request: Request,
    db: Session,
):

    query = db.query(models.BrandStorySections)

    brand_story_sections_all = query.all()
    brand_story_sections_all = (
        [new_data.to_dict() for new_data in brand_story_sections_all]
        if brand_story_sections_all
        else brand_story_sections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_story_sections_all": brand_story_sections_all},
    }
    return res


async def get_brand_story_sections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BrandStorySections)
    query = query.filter(and_(models.BrandStorySections.id == id))

    brand_story_sections_one = query.first()

    brand_story_sections_one = (
        (
            brand_story_sections_one.to_dict()
            if hasattr(brand_story_sections_one, "to_dict")
            else vars(brand_story_sections_one)
        )
        if brand_story_sections_one
        else brand_story_sections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_story_sections_one": brand_story_sections_one},
    }
    return res


async def post_brand_story_sections(
    request: Request,
    db: Session,
    raw_data: schemas.PostBrandStorySections,
):
    section_key: str = raw_data.section_key
    section_title: str = raw_data.section_title
    section_body: str = raw_data.section_body
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "section_key": section_key,
        "section_body": section_body,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "section_title": section_title,
    }
    new_brand_story_sections = models.BrandStorySections(**record_to_be_added)
    db.add(new_brand_story_sections)
    db.commit()
    db.refresh(new_brand_story_sections)
    brand_story_sections_inserted_record = new_brand_story_sections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "brand_story_sections_inserted_record": brand_story_sections_inserted_record
        },
    }
    return res


async def put_brand_story_sections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBrandStorySectionsId,
):
    id: str = raw_data.id
    section_key: str = raw_data.section_key
    section_title: str = raw_data.section_title
    section_body: str = raw_data.section_body
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BrandStorySections)
    query = query.filter(and_(models.BrandStorySections.id == id))
    brand_story_sections_edited_record = query.first()

    if brand_story_sections_edited_record:
        for key, value in {
            "id": id,
            "section_key": section_key,
            "section_body": section_body,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "section_title": section_title,
        }.items():
            setattr(brand_story_sections_edited_record, key, value)

        db.commit()

        db.refresh(brand_story_sections_edited_record)

        brand_story_sections_edited_record = (
            brand_story_sections_edited_record.to_dict()
            if hasattr(brand_story_sections_edited_record, "to_dict")
            else vars(brand_story_sections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "brand_story_sections_edited_record": brand_story_sections_edited_record
        },
    }
    return res


async def get_arch_support_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.ArchSupportProfiles)

    arch_support_profiles_all = query.all()
    arch_support_profiles_all = (
        [new_data.to_dict() for new_data in arch_support_profiles_all]
        if arch_support_profiles_all
        else arch_support_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arch_support_profiles_all": arch_support_profiles_all},
    }
    return res


async def get_arch_support_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ArchSupportProfiles)
    query = query.filter(and_(models.ArchSupportProfiles.id == id))

    arch_support_profiles_one = query.first()

    arch_support_profiles_one = (
        (
            arch_support_profiles_one.to_dict()
            if hasattr(arch_support_profiles_one, "to_dict")
            else vars(arch_support_profiles_one)
        )
        if arch_support_profiles_one
        else arch_support_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arch_support_profiles_one": arch_support_profiles_one},
    }
    return res


async def post_arch_support_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostArchSupportProfiles,
):
    profile_name: str = raw_data.profile_name
    symptom_description: str = raw_data.symptom_description
    icon_reference: str = raw_data.icon_reference
    recommendation_callout: str = raw_data.recommendation_callout
    display_order: Union[int, float] = raw_data.display_order

    record_to_be_added = {
        "profile_name": profile_name,
        "display_order": display_order,
        "icon_reference": icon_reference,
        "symptom_description": symptom_description,
        "recommendation_callout": recommendation_callout,
    }
    new_arch_support_profiles = models.ArchSupportProfiles(**record_to_be_added)
    db.add(new_arch_support_profiles)
    db.commit()
    db.refresh(new_arch_support_profiles)
    arch_support_profiles_inserted_record = new_arch_support_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "arch_support_profiles_inserted_record": arch_support_profiles_inserted_record
        },
    }
    return res


async def put_arch_support_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutArchSupportProfilesId,
):
    id: str = raw_data.id
    profile_name: str = raw_data.profile_name
    symptom_description: str = raw_data.symptom_description
    icon_reference: str = raw_data.icon_reference
    recommendation_callout: str = raw_data.recommendation_callout
    display_order: Union[int, float] = raw_data.display_order

    query = db.query(models.ArchSupportProfiles)
    query = query.filter(and_(models.ArchSupportProfiles.id == id))
    arch_support_profiles_edited_record = query.first()

    if arch_support_profiles_edited_record:
        for key, value in {
            "id": id,
            "profile_name": profile_name,
            "display_order": display_order,
            "icon_reference": icon_reference,
            "symptom_description": symptom_description,
            "recommendation_callout": recommendation_callout,
        }.items():
            setattr(arch_support_profiles_edited_record, key, value)

        db.commit()

        db.refresh(arch_support_profiles_edited_record)

        arch_support_profiles_edited_record = (
            arch_support_profiles_edited_record.to_dict()
            if hasattr(arch_support_profiles_edited_record, "to_dict")
            else vars(arch_support_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "arch_support_profiles_edited_record": arch_support_profiles_edited_record
        },
    }
    return res


async def delete_arch_support_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ArchSupportProfiles)
    query = query.filter(and_(models.ArchSupportProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        arch_support_profiles_deleted = record_to_delete.to_dict()
    else:
        arch_support_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arch_support_profiles_deleted": arch_support_profiles_deleted},
    }
    return res


async def get_collections(
    request: Request,
    db: Session,
):

    query = db.query(models.Collections)

    collections_all = query.all()
    collections_all = (
        [new_data.to_dict() for new_data in collections_all]
        if collections_all
        else collections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_all": collections_all},
    }
    return res


async def get_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Collections)
    query = query.filter(and_(models.Collections.id == id))

    collections_one = query.first()

    collections_one = (
        (
            collections_one.to_dict()
            if hasattr(collections_one, "to_dict")
            else vars(collections_one)
        )
        if collections_one
        else collections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_one": collections_one},
    }
    return res


async def post_collections(
    request: Request,
    db: Session,
    raw_data: schemas.PostCollections,
):
    title: str = raw_data.title
    slug: str = raw_data.slug
    tagline: str = raw_data.tagline
    hero_image_url: str = raw_data.hero_image_url
    accent_colour_hex: str = raw_data.accent_colour_hex
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "slug": slug,
        "title": title,
        "tagline": tagline,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "hero_image_url": hero_image_url,
        "accent_colour_hex": accent_colour_hex,
    }
    new_collections = models.Collections(**record_to_be_added)
    db.add(new_collections)
    db.commit()
    db.refresh(new_collections)
    collections_inserted_record = new_collections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_inserted_record": collections_inserted_record},
    }
    return res


async def get_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.OrderItems)

    order_items_all = query.all()
    order_items_all = (
        [new_data.to_dict() for new_data in order_items_all]
        if order_items_all
        else order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_all": order_items_all},
    }
    return res


async def get_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    order_items_one = query.first()

    order_items_one = (
        (
            order_items_one.to_dict()
            if hasattr(order_items_one, "to_dict")
            else vars(order_items_one)
        )
        if order_items_one
        else order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_one": order_items_one},
    }
    return res


async def post_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrderItems,
):
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    size: str = raw_data.size
    unit_price: float = raw_data.unit_price

    record_to_be_added = {
        "size": size,
        "order_id": order_id,
        "quantity": quantity,
        "product_id": product_id,
        "unit_price": unit_price,
    }
    new_order_items = models.OrderItems(**record_to_be_added)
    db.add(new_order_items)
    db.commit()
    db.refresh(new_order_items)
    order_items_inserted_record = new_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_inserted_record": order_items_inserted_record},
    }
    return res


async def put_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrderItemsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    size: str = raw_data.size
    unit_price: float = raw_data.unit_price

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))
    order_items_edited_record = query.first()

    if order_items_edited_record:
        for key, value in {
            "id": id,
            "size": size,
            "order_id": order_id,
            "quantity": quantity,
            "product_id": product_id,
            "unit_price": unit_price,
        }.items():
            setattr(order_items_edited_record, key, value)

        db.commit()

        db.refresh(order_items_edited_record)

        order_items_edited_record = (
            order_items_edited_record.to_dict()
            if hasattr(order_items_edited_record, "to_dict")
            else vars(order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_edited_record": order_items_edited_record},
    }
    return res


async def delete_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        order_items_deleted = record_to_delete.to_dict()
    else:
        order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_deleted": order_items_deleted},
    }
    return res


async def get_product_colour_variants(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductColourVariants)

    product_colour_variants_all = query.all()
    product_colour_variants_all = (
        [new_data.to_dict() for new_data in product_colour_variants_all]
        if product_colour_variants_all
        else product_colour_variants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_colour_variants_all": product_colour_variants_all},
    }
    return res


async def get_product_colour_variants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductColourVariants)
    query = query.filter(and_(models.ProductColourVariants.id == id))

    product_colour_variants_one = query.first()

    product_colour_variants_one = (
        (
            product_colour_variants_one.to_dict()
            if hasattr(product_colour_variants_one, "to_dict")
            else vars(product_colour_variants_one)
        )
        if product_colour_variants_one
        else product_colour_variants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_colour_variants_one": product_colour_variants_one},
    }
    return res


async def post_product_colour_variants(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductColourVariants,
):
    product_id: Union[int, float] = raw_data.product_id
    colour_name: str = raw_data.colour_name
    colour_hex: str = raw_data.colour_hex
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "colour_hex": colour_hex,
        "product_id": product_id,
        "colour_name": colour_name,
        "created_at_dt": created_at_dt,
        "stock_quantity": stock_quantity,
    }
    new_product_colour_variants = models.ProductColourVariants(**record_to_be_added)
    db.add(new_product_colour_variants)
    db.commit()
    db.refresh(new_product_colour_variants)
    product_colour_variants_inserted_record = new_product_colour_variants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_colour_variants_inserted_record": product_colour_variants_inserted_record
        },
    }
    return res


async def put_product_colour_variants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductColourVariantsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    colour_name: str = raw_data.colour_name
    colour_hex: str = raw_data.colour_hex
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProductColourVariants)
    query = query.filter(and_(models.ProductColourVariants.id == id))
    product_colour_variants_edited_record = query.first()

    if product_colour_variants_edited_record:
        for key, value in {
            "id": id,
            "colour_hex": colour_hex,
            "product_id": product_id,
            "colour_name": colour_name,
            "created_at_dt": created_at_dt,
            "stock_quantity": stock_quantity,
        }.items():
            setattr(product_colour_variants_edited_record, key, value)

        db.commit()

        db.refresh(product_colour_variants_edited_record)

        product_colour_variants_edited_record = (
            product_colour_variants_edited_record.to_dict()
            if hasattr(product_colour_variants_edited_record, "to_dict")
            else vars(product_colour_variants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_colour_variants_edited_record": product_colour_variants_edited_record
        },
    }
    return res


async def delete_product_colour_variants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductColourVariants)
    query = query.filter(and_(models.ProductColourVariants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_colour_variants_deleted = record_to_delete.to_dict()
    else:
        product_colour_variants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_colour_variants_deleted": product_colour_variants_deleted},
    }
    return res


async def get_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.Orders)

    orders_all = query.all()
    orders_all = (
        [new_data.to_dict() for new_data in orders_all] if orders_all else orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_all": orders_all},
    }
    return res


async def get_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    orders_one = query.first()

    orders_one = (
        (orders_one.to_dict() if hasattr(orders_one, "to_dict") else vars(orders_one))
        if orders_one
        else orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_one": orders_one},
    }
    return res


async def post_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrders,
):
    user_id: Union[int, float] = raw_data.user_id
    total_amount: float = raw_data.total_amount
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
    }
    new_orders = models.Orders(**record_to_be_added)
    db.add(new_orders)
    db.commit()
    db.refresh(new_orders)
    orders_inserted_record = new_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_inserted_record": orders_inserted_record},
    }
    return res


async def put_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrdersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    total_amount: float = raw_data.total_amount
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))
    orders_edited_record = query.first()

    if orders_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(orders_edited_record, key, value)

        db.commit()

        db.refresh(orders_edited_record)

        orders_edited_record = (
            orders_edited_record.to_dict()
            if hasattr(orders_edited_record, "to_dict")
            else vars(orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_edited_record": orders_edited_record},
    }
    return res


async def delete_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        orders_deleted = record_to_delete.to_dict()
    else:
        orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_deleted": orders_deleted},
    }
    return res


async def delete_brand_story_sections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BrandStorySections)
    query = query.filter(and_(models.BrandStorySections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        brand_story_sections_deleted = record_to_delete.to_dict()
    else:
        brand_story_sections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_story_sections_deleted": brand_story_sections_deleted},
    }
    return res


async def get_collection_products(
    request: Request,
    db: Session,
):

    query = db.query(models.CollectionProducts)

    collection_products_all = query.all()
    collection_products_all = (
        [new_data.to_dict() for new_data in collection_products_all]
        if collection_products_all
        else collection_products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_products_all": collection_products_all},
    }
    return res


async def get_collection_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CollectionProducts)
    query = query.filter(and_(models.CollectionProducts.id == id))

    collection_products_one = query.first()

    collection_products_one = (
        (
            collection_products_one.to_dict()
            if hasattr(collection_products_one, "to_dict")
            else vars(collection_products_one)
        )
        if collection_products_one
        else collection_products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_products_one": collection_products_one},
    }
    return res


async def post_collection_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostCollectionProducts,
):
    collection_id: Union[int, float] = raw_data.collection_id
    product_id: Union[int, float] = raw_data.product_id
    display_order: Union[int, float] = raw_data.display_order

    record_to_be_added = {
        "product_id": product_id,
        "collection_id": collection_id,
        "display_order": display_order,
    }
    new_collection_products = models.CollectionProducts(**record_to_be_added)
    db.add(new_collection_products)
    db.commit()
    db.refresh(new_collection_products)
    collection_products_inserted_record = new_collection_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "collection_products_inserted_record": collection_products_inserted_record
        },
    }
    return res


async def delete_product_feature_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductFeatureTags)
    query = query.filter(and_(models.ProductFeatureTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_feature_tags_deleted = record_to_delete.to_dict()
    else:
        product_feature_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_feature_tags_deleted": product_feature_tags_deleted},
    }
    return res


async def delete_technology_features_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TechnologyFeatures)
    query = query.filter(and_(models.TechnologyFeatures.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        technology_features_deleted = record_to_delete.to_dict()
    else:
        technology_features_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"technology_features_deleted": technology_features_deleted},
    }
    return res


async def put_collections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCollectionsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    slug: str = raw_data.slug
    tagline: str = raw_data.tagline
    hero_image_url: str = raw_data.hero_image_url
    accent_colour_hex: str = raw_data.accent_colour_hex
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Collections)
    query = query.filter(and_(models.Collections.id == id))
    collections_edited_record = query.first()

    if collections_edited_record:
        for key, value in {
            "id": id,
            "slug": slug,
            "title": title,
            "tagline": tagline,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "hero_image_url": hero_image_url,
            "accent_colour_hex": accent_colour_hex,
        }.items():
            setattr(collections_edited_record, key, value)

        db.commit()

        db.refresh(collections_edited_record)

        collections_edited_record = (
            collections_edited_record.to_dict()
            if hasattr(collections_edited_record, "to_dict")
            else vars(collections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_edited_record": collections_edited_record},
    }
    return res


async def delete_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Collections)
    query = query.filter(and_(models.Collections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        collections_deleted = record_to_delete.to_dict()
    else:
        collections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_deleted": collections_deleted},
    }
    return res


async def put_collection_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCollectionProductsId,
):
    id: str = raw_data.id
    collection_id: Union[int, float] = raw_data.collection_id
    product_id: Union[int, float] = raw_data.product_id
    display_order: Union[int, float] = raw_data.display_order

    query = db.query(models.CollectionProducts)
    query = query.filter(and_(models.CollectionProducts.id == id))
    collection_products_edited_record = query.first()

    if collection_products_edited_record:
        for key, value in {
            "id": id,
            "product_id": product_id,
            "collection_id": collection_id,
            "display_order": display_order,
        }.items():
            setattr(collection_products_edited_record, key, value)

        db.commit()

        db.refresh(collection_products_edited_record)

        collection_products_edited_record = (
            collection_products_edited_record.to_dict()
            if hasattr(collection_products_edited_record, "to_dict")
            else vars(collection_products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "collection_products_edited_record": collection_products_edited_record
        },
    }
    return res


async def delete_collection_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CollectionProducts)
    query = query.filter(and_(models.CollectionProducts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        collection_products_deleted = record_to_delete.to_dict()
    else:
        collection_products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_products_deleted": collection_products_deleted},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def get_limited_edition_drops(
    request: Request,
    db: Session,
):

    query = db.query(models.LimitedEditionDrops)

    limited_edition_drops_all = query.all()
    limited_edition_drops_all = (
        [new_data.to_dict() for new_data in limited_edition_drops_all]
        if limited_edition_drops_all
        else limited_edition_drops_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"limited_edition_drops_all": limited_edition_drops_all},
    }
    return res


async def get_limited_edition_drops_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LimitedEditionDrops)
    query = query.filter(and_(models.LimitedEditionDrops.id == id))

    limited_edition_drops_one = query.first()

    limited_edition_drops_one = (
        (
            limited_edition_drops_one.to_dict()
            if hasattr(limited_edition_drops_one, "to_dict")
            else vars(limited_edition_drops_one)
        )
        if limited_edition_drops_one
        else limited_edition_drops_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"limited_edition_drops_one": limited_edition_drops_one},
    }
    return res


async def post_limited_edition_drops(
    request: Request,
    db: Session,
    raw_data: schemas.PostLimitedEditionDrops,
):
    product_id: Union[int, float] = raw_data.product_id
    drop_name: str = raw_data.drop_name
    collaborator_name: str = raw_data.collaborator_name
    drop_start_dt: str = convert_to_datetime(raw_data.drop_start_dt)
    drop_end_dt: str = convert_to_datetime(raw_data.drop_end_dt)
    total_pairs_available: Union[int, float] = raw_data.total_pairs_available
    pairs_remaining: Union[int, float] = raw_data.pairs_remaining
    signed_badge_copy: str = raw_data.signed_badge_copy
    certificate_of_authenticity_text: str = raw_data.certificate_of_authenticity_text
    collaborator_photo_url: str = raw_data.collaborator_photo_url
    cta_label: str = raw_data.cta_label
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "cta_label": cta_label,
        "drop_name": drop_name,
        "is_active": is_active,
        "product_id": product_id,
        "drop_end_dt": drop_end_dt,
        "created_at_dt": created_at_dt,
        "drop_start_dt": drop_start_dt,
        "pairs_remaining": pairs_remaining,
        "collaborator_name": collaborator_name,
        "signed_badge_copy": signed_badge_copy,
        "total_pairs_available": total_pairs_available,
        "collaborator_photo_url": collaborator_photo_url,
        "certificate_of_authenticity_text": certificate_of_authenticity_text,
    }
    new_limited_edition_drops = models.LimitedEditionDrops(**record_to_be_added)
    db.add(new_limited_edition_drops)
    db.commit()
    db.refresh(new_limited_edition_drops)
    limited_edition_drops_inserted_record = new_limited_edition_drops.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "limited_edition_drops_inserted_record": limited_edition_drops_inserted_record
        },
    }
    return res


async def put_limited_edition_drops_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLimitedEditionDropsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    drop_name: str = raw_data.drop_name
    collaborator_name: str = raw_data.collaborator_name
    drop_start_dt: str = convert_to_datetime(raw_data.drop_start_dt)
    drop_end_dt: str = convert_to_datetime(raw_data.drop_end_dt)
    total_pairs_available: Union[int, float] = raw_data.total_pairs_available
    pairs_remaining: Union[int, float] = raw_data.pairs_remaining
    signed_badge_copy: str = raw_data.signed_badge_copy
    certificate_of_authenticity_text: str = raw_data.certificate_of_authenticity_text
    collaborator_photo_url: str = raw_data.collaborator_photo_url
    cta_label: str = raw_data.cta_label
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LimitedEditionDrops)
    query = query.filter(and_(models.LimitedEditionDrops.id == id))
    limited_edition_drops_edited_record = query.first()

    if limited_edition_drops_edited_record:
        for key, value in {
            "id": id,
            "cta_label": cta_label,
            "drop_name": drop_name,
            "is_active": is_active,
            "product_id": product_id,
            "drop_end_dt": drop_end_dt,
            "created_at_dt": created_at_dt,
            "drop_start_dt": drop_start_dt,
            "pairs_remaining": pairs_remaining,
            "collaborator_name": collaborator_name,
            "signed_badge_copy": signed_badge_copy,
            "total_pairs_available": total_pairs_available,
            "collaborator_photo_url": collaborator_photo_url,
            "certificate_of_authenticity_text": certificate_of_authenticity_text,
        }.items():
            setattr(limited_edition_drops_edited_record, key, value)

        db.commit()

        db.refresh(limited_edition_drops_edited_record)

        limited_edition_drops_edited_record = (
            limited_edition_drops_edited_record.to_dict()
            if hasattr(limited_edition_drops_edited_record, "to_dict")
            else vars(limited_edition_drops_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "limited_edition_drops_edited_record": limited_edition_drops_edited_record
        },
    }
    return res


async def delete_limited_edition_drops_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LimitedEditionDrops)
    query = query.filter(and_(models.LimitedEditionDrops.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        limited_edition_drops_deleted = record_to_delete.to_dict()
    else:
        limited_edition_drops_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"limited_edition_drops_deleted": limited_edition_drops_deleted},
    }
    return res


async def get_waitlist_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.WaitlistEntries)

    waitlist_entries_all = query.all()
    waitlist_entries_all = (
        [new_data.to_dict() for new_data in waitlist_entries_all]
        if waitlist_entries_all
        else waitlist_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waitlist_entries_all": waitlist_entries_all},
    }
    return res


async def get_waitlist_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WaitlistEntries)
    query = query.filter(and_(models.WaitlistEntries.id == id))

    waitlist_entries_one = query.first()

    waitlist_entries_one = (
        (
            waitlist_entries_one.to_dict()
            if hasattr(waitlist_entries_one, "to_dict")
            else vars(waitlist_entries_one)
        )
        if waitlist_entries_one
        else waitlist_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waitlist_entries_one": waitlist_entries_one},
    }
    return res


async def post_waitlist_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostWaitlistEntries,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    limited_edition_drop_id: Union[int, float] = raw_data.limited_edition_drop_id
    email: str = raw_data.email
    size_requested: str = raw_data.size_requested
    notified: Union[int, float] = raw_data.notified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "user_id": user_id,
        "notified": notified,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
        "size_requested": size_requested,
        "limited_edition_drop_id": limited_edition_drop_id,
    }
    new_waitlist_entries = models.WaitlistEntries(**record_to_be_added)
    db.add(new_waitlist_entries)
    db.commit()
    db.refresh(new_waitlist_entries)
    waitlist_entries_inserted_record = new_waitlist_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waitlist_entries_inserted_record": waitlist_entries_inserted_record},
    }
    return res


async def put_wishlists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWishlistsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))
    wishlists_edited_record = query.first()

    if wishlists_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(wishlists_edited_record, key, value)

        db.commit()

        db.refresh(wishlists_edited_record)

        wishlists_edited_record = (
            wishlists_edited_record.to_dict()
            if hasattr(wishlists_edited_record, "to_dict")
            else vars(wishlists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_edited_record": wishlists_edited_record},
    }
    return res


async def delete_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wishlists_deleted = record_to_delete.to_dict()
    else:
        wishlists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_deleted": wishlists_deleted},
    }
    return res


async def put_waitlist_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWaitlistEntriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    limited_edition_drop_id: Union[int, float] = raw_data.limited_edition_drop_id
    email: str = raw_data.email
    size_requested: str = raw_data.size_requested
    notified: Union[int, float] = raw_data.notified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WaitlistEntries)
    query = query.filter(and_(models.WaitlistEntries.id == id))
    waitlist_entries_edited_record = query.first()

    if waitlist_entries_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "user_id": user_id,
            "notified": notified,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
            "size_requested": size_requested,
            "limited_edition_drop_id": limited_edition_drop_id,
        }.items():
            setattr(waitlist_entries_edited_record, key, value)

        db.commit()

        db.refresh(waitlist_entries_edited_record)

        waitlist_entries_edited_record = (
            waitlist_entries_edited_record.to_dict()
            if hasattr(waitlist_entries_edited_record, "to_dict")
            else vars(waitlist_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waitlist_entries_edited_record": waitlist_entries_edited_record},
    }
    return res


async def delete_waitlist_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WaitlistEntries)
    query = query.filter(and_(models.WaitlistEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        waitlist_entries_deleted = record_to_delete.to_dict()
    else:
        waitlist_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waitlist_entries_deleted": waitlist_entries_deleted},
    }
    return res
