from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class ArchSupportProductRecommendations(Base):
    __tablename__ = "arch_support_product_recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    arch_support_profile_id = Column(Integer)
    product_id = Column(Integer)
    recommendation_note = Column(String, nullable=True)
    display_order = Column(Integer)


class ArchSupportProfiles(Base):
    __tablename__ = "arch_support_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_name = Column(String)
    symptom_description = Column(String)
    icon_reference = Column(String, nullable=True)
    recommendation_callout = Column(String, nullable=True)
    display_order = Column(Integer)


class BrandStorySections(Base):
    __tablename__ = "brand_story_sections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    section_key = Column(String)
    section_title = Column(String, nullable=True)
    section_body = Column(String)
    display_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CartItems(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    product_id = Column(Integer)
    quantity = Column(Integer)
    size = Column(String)
    colour_variant_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CollectionProducts(Base):
    __tablename__ = "collection_products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    collection_id = Column(Integer)
    product_id = Column(Integer)
    display_order = Column(Integer)


class Collections(Base):
    __tablename__ = "collections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    slug = Column(String)
    tagline = Column(String, nullable=True)
    hero_image_url = Column(String, nullable=True)
    accent_colour_hex = Column(String, nullable=True)
    display_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LimitedEditionDrops(Base):
    __tablename__ = "limited_edition_drops"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer)
    drop_name = Column(String)
    collaborator_name = Column(String)
    drop_start_dt = Column(DateTime, server_default=text_sql("now()"))
    drop_end_dt = Column(DateTime, server_default=text_sql("now()"))
    total_pairs_available = Column(Integer)
    pairs_remaining = Column(Integer)
    signed_badge_copy = Column(String, nullable=True)
    certificate_of_authenticity_text = Column(String, nullable=True)
    collaborator_photo_url = Column(String, nullable=True)
    cta_label = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OrderItems(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    product_id = Column(Integer)
    quantity = Column(Integer)
    size = Column(String)
    unit_price = Column(Float)


class Orders(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    total_amount = Column(Float)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ProductColourVariants(Base):
    __tablename__ = "product_colour_variants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer)
    colour_name = Column(String)
    colour_hex = Column(String, nullable=True)
    stock_quantity = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ProductFeatureTags(Base):
    __tablename__ = "product_feature_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer)
    tag_name = Column(String)
    tag_colour = Column(String, nullable=True)


class ProductImages(Base):
    __tablename__ = "product_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer)
    image_url = Column(String)
    image_type = Column(String)
    display_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ProductSizes(Base):
    __tablename__ = "product_sizes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer)
    size_india = Column(String)
    size_eu = Column(String, nullable=True)
    size_uk = Column(String, nullable=True)
    size_us = Column(String, nullable=True)
    stock_quantity = Column(Integer)


class Products(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    collection_type = Column(String)
    price = Column(Float)
    stock_quantity = Column(Integer)
    is_limited_edition = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reviews(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    product_id = Column(Integer)
    rating = Column(Integer)
    review_text = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TechnologyFeatures(Base):
    __tablename__ = "technology_features"

    id = Column(Integer, primary_key=True, autoincrement=True)
    feature_name = Column(String)
    short_descriptor = Column(String, nullable=True)
    icon_reference = Column(String, nullable=True)
    data_metric = Column(String, nullable=True)
    section_colour_hex = Column(String, nullable=True)
    display_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Testimonials(Base):
    __tablename__ = "testimonials"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reviewer_name = Column(String)
    reviewer_city = Column(String, nullable=True)
    star_rating = Column(Integer)
    review_text = Column(String)
    product_id = Column(Integer, nullable=True)
    photo_url = Column(String, nullable=True)
    is_featured = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WaitlistEntries(Base):
    __tablename__ = "waitlist_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    product_id = Column(Integer)
    limited_edition_drop_id = Column(Integer, nullable=True)
    email = Column(String)
    size_requested = Column(String, nullable=True)
    notified = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Wishlists(Base):
    __tablename__ = "wishlists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    product_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


