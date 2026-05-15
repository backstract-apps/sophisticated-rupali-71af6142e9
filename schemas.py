from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ArchSupportProductRecommendations(BaseModel):
    arch_support_profile_id: int
    product_id: int
    recommendation_note: Optional[str]=None
    display_order: int


class ReadArchSupportProductRecommendations(BaseModel):
    arch_support_profile_id: int
    product_id: int
    recommendation_note: Optional[str]=None
    display_order: int
    class Config:
        from_attributes = True


class ArchSupportProfiles(BaseModel):
    profile_name: str
    symptom_description: str
    icon_reference: Optional[str]=None
    recommendation_callout: Optional[str]=None
    display_order: int


class ReadArchSupportProfiles(BaseModel):
    profile_name: str
    symptom_description: str
    icon_reference: Optional[str]=None
    recommendation_callout: Optional[str]=None
    display_order: int
    class Config:
        from_attributes = True


class BrandStorySections(BaseModel):
    section_key: str
    section_title: Optional[str]=None
    section_body: str
    display_order: int
    created_at_dt: Optional[Any]=None


class ReadBrandStorySections(BaseModel):
    section_key: str
    section_title: Optional[str]=None
    section_body: str
    display_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CartItems(BaseModel):
    user_id: int
    product_id: int
    quantity: int
    size: str
    colour_variant_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCartItems(BaseModel):
    user_id: int
    product_id: int
    quantity: int
    size: str
    colour_variant_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CollectionProducts(BaseModel):
    collection_id: int
    product_id: int
    display_order: int


class ReadCollectionProducts(BaseModel):
    collection_id: int
    product_id: int
    display_order: int
    class Config:
        from_attributes = True


class Collections(BaseModel):
    title: str
    slug: str
    tagline: Optional[str]=None
    hero_image_url: Optional[str]=None
    accent_colour_hex: Optional[str]=None
    display_order: int
    created_at_dt: Optional[Any]=None


class ReadCollections(BaseModel):
    title: str
    slug: str
    tagline: Optional[str]=None
    hero_image_url: Optional[str]=None
    accent_colour_hex: Optional[str]=None
    display_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LimitedEditionDrops(BaseModel):
    product_id: int
    drop_name: str
    collaborator_name: str
    drop_start_dt: Any
    drop_end_dt: Any
    total_pairs_available: int
    pairs_remaining: int
    signed_badge_copy: Optional[str]=None
    certificate_of_authenticity_text: Optional[str]=None
    collaborator_photo_url: Optional[str]=None
    cta_label: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadLimitedEditionDrops(BaseModel):
    product_id: int
    drop_name: str
    collaborator_name: str
    drop_start_dt: Any
    drop_end_dt: Any
    total_pairs_available: int
    pairs_remaining: int
    signed_badge_copy: Optional[str]=None
    certificate_of_authenticity_text: Optional[str]=None
    collaborator_photo_url: Optional[str]=None
    cta_label: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OrderItems(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    size: str
    unit_price: float


class ReadOrderItems(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    size: str
    unit_price: float
    class Config:
        from_attributes = True


class Orders(BaseModel):
    user_id: int
    total_amount: float
    status: str
    created_at_dt: Optional[Any]=None


class ReadOrders(BaseModel):
    user_id: int
    total_amount: float
    status: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductColourVariants(BaseModel):
    product_id: int
    colour_name: str
    colour_hex: Optional[str]=None
    stock_quantity: int
    created_at_dt: Optional[Any]=None


class ReadProductColourVariants(BaseModel):
    product_id: int
    colour_name: str
    colour_hex: Optional[str]=None
    stock_quantity: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductFeatureTags(BaseModel):
    product_id: int
    tag_name: str
    tag_colour: Optional[str]=None


class ReadProductFeatureTags(BaseModel):
    product_id: int
    tag_name: str
    tag_colour: Optional[str]=None
    class Config:
        from_attributes = True


class ProductImages(BaseModel):
    product_id: int
    image_url: str
    image_type: str
    display_order: int
    created_at_dt: Optional[Any]=None


class ReadProductImages(BaseModel):
    product_id: int
    image_url: str
    image_type: str
    display_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductSizes(BaseModel):
    product_id: int
    size_india: str
    size_eu: Optional[str]=None
    size_uk: Optional[str]=None
    size_us: Optional[str]=None
    stock_quantity: int


class ReadProductSizes(BaseModel):
    product_id: int
    size_india: str
    size_eu: Optional[str]=None
    size_uk: Optional[str]=None
    size_us: Optional[str]=None
    stock_quantity: int
    class Config:
        from_attributes = True


class Products(BaseModel):
    name: str
    collection_type: str
    price: float
    stock_quantity: int
    is_limited_edition: int
    created_at_dt: Optional[Any]=None


class ReadProducts(BaseModel):
    name: str
    collection_type: str
    price: float
    stock_quantity: int
    is_limited_edition: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    user_id: int
    product_id: int
    rating: int
    review_text: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    user_id: int
    product_id: int
    rating: int
    review_text: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TechnologyFeatures(BaseModel):
    feature_name: str
    short_descriptor: Optional[str]=None
    icon_reference: Optional[str]=None
    data_metric: Optional[str]=None
    section_colour_hex: Optional[str]=None
    display_order: int
    created_at_dt: Optional[Any]=None


class ReadTechnologyFeatures(BaseModel):
    feature_name: str
    short_descriptor: Optional[str]=None
    icon_reference: Optional[str]=None
    data_metric: Optional[str]=None
    section_colour_hex: Optional[str]=None
    display_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Testimonials(BaseModel):
    reviewer_name: str
    reviewer_city: Optional[str]=None
    star_rating: int
    review_text: str
    product_id: Optional[Union[int, float]]=None
    photo_url: Optional[str]=None
    is_featured: int
    created_at_dt: Optional[Any]=None


class ReadTestimonials(BaseModel):
    reviewer_name: str
    reviewer_city: Optional[str]=None
    star_rating: int
    review_text: str
    product_id: Optional[Union[int, float]]=None
    photo_url: Optional[str]=None
    is_featured: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WaitlistEntries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: int
    limited_edition_drop_id: Optional[Union[int, float]]=None
    email: str
    size_requested: Optional[str]=None
    notified: int
    created_at_dt: Optional[Any]=None


class ReadWaitlistEntries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: int
    limited_edition_drop_id: Optional[Union[int, float]]=None
    email: str
    size_requested: Optional[str]=None
    notified: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Wishlists(BaseModel):
    user_id: int
    product_id: int
    created_at_dt: Optional[Any]=None


class ReadWishlists(BaseModel):
    user_id: int
    product_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostProducts(BaseModel):
    name: str = Field(..., max_length=255)
    collection_type: str = Field(..., max_length=50)
    price: Any = Field(...)
    stock_quantity: Union[int, float] = Field(...)
    is_limited_edition: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    collection_type: str = Field(..., max_length=50)
    price: Any = Field(...)
    stock_quantity: Union[int, float] = Field(...)
    is_limited_edition: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductImages(BaseModel):
    product_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    image_type: str = Field(..., max_length=50)
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    image_type: str = Field(..., max_length=50)
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    review_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    review_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTechnologyFeatures(BaseModel):
    feature_name: str = Field(..., max_length=255)
    short_descriptor: Optional[str]=None
    icon_reference: Optional[str]=None
    data_metric: Optional[str]=None
    section_colour_hex: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTechnologyFeaturesId(BaseModel):
    id: str = Field(..., max_length=100)
    feature_name: str = Field(..., max_length=255)
    short_descriptor: Optional[str]=None
    icon_reference: Optional[str]=None
    data_metric: Optional[str]=None
    section_colour_hex: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductFeatureTags(BaseModel):
    product_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=100)
    tag_colour: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductFeatureTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=100)
    tag_colour: Optional[str]=None

    class Config:
        from_attributes = True



class PostTestimonials(BaseModel):
    reviewer_name: str = Field(..., max_length=255)
    reviewer_city: Optional[str]=None
    star_rating: Union[int, float] = Field(...)
    review_text: str = Field(..., max_length=100)
    product_id: Optional[Union[int, float]]=None
    photo_url: Optional[str]=None
    is_featured: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTestimonialsId(BaseModel):
    id: str = Field(..., max_length=100)
    reviewer_name: str = Field(..., max_length=255)
    reviewer_city: Optional[str]=None
    star_rating: Union[int, float] = Field(...)
    review_text: str = Field(..., max_length=100)
    product_id: Optional[Union[int, float]]=None
    photo_url: Optional[str]=None
    is_featured: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductSizes(BaseModel):
    product_id: Union[int, float] = Field(...)
    size_india: str = Field(..., max_length=10)
    size_eu: Optional[str]=None
    size_uk: Optional[str]=None
    size_us: Optional[str]=None
    stock_quantity: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutProductSizesId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    size_india: str = Field(..., max_length=10)
    size_eu: Optional[str]=None
    size_uk: Optional[str]=None
    size_us: Optional[str]=None
    stock_quantity: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostWishlists(BaseModel):
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCartItems(BaseModel):
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    size: str = Field(..., max_length=10)
    colour_variant_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCartItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    size: str = Field(..., max_length=10)
    colour_variant_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostArchSupportProductRecommendations(BaseModel):
    arch_support_profile_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    recommendation_note: Optional[str]=None
    display_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutArchSupportProductRecommendationsId(BaseModel):
    id: str = Field(..., max_length=100)
    arch_support_profile_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    recommendation_note: Optional[str]=None
    display_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostBrandStorySections(BaseModel):
    section_key: str = Field(..., max_length=100)
    section_title: Optional[str]=None
    section_body: str = Field(..., max_length=100)
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBrandStorySectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    section_key: str = Field(..., max_length=100)
    section_title: Optional[str]=None
    section_body: str = Field(..., max_length=100)
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostArchSupportProfiles(BaseModel):
    profile_name: str = Field(..., max_length=255)
    symptom_description: str = Field(..., max_length=100)
    icon_reference: Optional[str]=None
    recommendation_callout: Optional[str]=None
    display_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutArchSupportProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_name: str = Field(..., max_length=255)
    symptom_description: str = Field(..., max_length=100)
    icon_reference: Optional[str]=None
    recommendation_callout: Optional[str]=None
    display_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostCollections(BaseModel):
    title: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    tagline: Optional[str]=None
    hero_image_url: Optional[str]=None
    accent_colour_hex: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrderItems(BaseModel):
    order_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    size: str = Field(..., max_length=10)
    unit_price: Any = Field(...)

    class Config:
        from_attributes = True



class PutOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    size: str = Field(..., max_length=10)
    unit_price: Any = Field(...)

    class Config:
        from_attributes = True



class PostProductColourVariants(BaseModel):
    product_id: Union[int, float] = Field(...)
    colour_name: str = Field(..., max_length=100)
    colour_hex: Optional[str]=None
    stock_quantity: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductColourVariantsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    colour_name: str = Field(..., max_length=100)
    colour_hex: Optional[str]=None
    stock_quantity: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrders(BaseModel):
    user_id: Union[int, float] = Field(...)
    total_amount: Any = Field(...)
    status: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    total_amount: Any = Field(...)
    status: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCollectionProducts(BaseModel):
    collection_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    display_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutCollectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    tagline: Optional[str]=None
    hero_image_url: Optional[str]=None
    accent_colour_hex: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCollectionProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    collection_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    display_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostLimitedEditionDrops(BaseModel):
    product_id: Union[int, float] = Field(...)
    drop_name: str = Field(..., max_length=255)
    collaborator_name: str = Field(..., max_length=255)
    drop_start_dt: str = Field(..., max_length=100)
    drop_end_dt: str = Field(..., max_length=100)
    total_pairs_available: Union[int, float] = Field(...)
    pairs_remaining: Union[int, float] = Field(...)
    signed_badge_copy: Optional[str]=None
    certificate_of_authenticity_text: Optional[str]=None
    collaborator_photo_url: Optional[str]=None
    cta_label: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLimitedEditionDropsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    drop_name: str = Field(..., max_length=255)
    collaborator_name: str = Field(..., max_length=255)
    drop_start_dt: str = Field(..., max_length=100)
    drop_end_dt: str = Field(..., max_length=100)
    total_pairs_available: Union[int, float] = Field(...)
    pairs_remaining: Union[int, float] = Field(...)
    signed_badge_copy: Optional[str]=None
    certificate_of_authenticity_text: Optional[str]=None
    collaborator_photo_url: Optional[str]=None
    cta_label: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWaitlistEntries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Union[int, float] = Field(...)
    limited_edition_drop_id: Optional[Union[int, float]]=None
    email: str = Field(..., max_length=255)
    size_requested: Optional[str]=None
    notified: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWishlistsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWaitlistEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    product_id: Union[int, float] = Field(...)
    limited_edition_drop_id: Optional[Union[int, float]]=None
    email: str = Field(..., max_length=255)
    size_requested: Optional[str]=None
    notified: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTechnologyFeaturesIdQueryParams(BaseModel):
    """Query parameter validation for get_technology_features_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductFeatureTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_feature_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTestimonialsIdQueryParams(BaseModel):
    """Query parameter validation for get_testimonials_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductSizesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_sizes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductSizesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_sizes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for get_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTestimonialsIdQueryParams(BaseModel):
    """Query parameter validation for delete_testimonials_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetArchSupportProductRecommendationsIdQueryParams(BaseModel):
    """Query parameter validation for get_arch_support_product_recommendations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteArchSupportProductRecommendationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_arch_support_product_recommendations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBrandStorySectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_brand_story_sections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetArchSupportProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_arch_support_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteArchSupportProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_arch_support_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductColourVariantsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_colour_variants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductColourVariantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_colour_variants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBrandStorySectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_brand_story_sections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCollectionProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_collection_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductFeatureTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_feature_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTechnologyFeaturesIdQueryParams(BaseModel):
    """Query parameter validation for delete_technology_features_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCollectionProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_collection_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLimitedEditionDropsIdQueryParams(BaseModel):
    """Query parameter validation for get_limited_edition_drops_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLimitedEditionDropsIdQueryParams(BaseModel):
    """Query parameter validation for delete_limited_edition_drops_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWaitlistEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_waitlist_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWaitlistEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_waitlist_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
