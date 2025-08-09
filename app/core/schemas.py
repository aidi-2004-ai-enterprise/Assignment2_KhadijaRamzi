# schemas.py

# Import Libraries
from enum import Enum
from pydantic import BaseModel, Field, field_validator

# Define enums for Island
class Island(str, Enum):
    Torgersen = "Torgersen"
    Biscoe = "Biscoe"
    Dream = "Dream"

# Define enums for sex
class Sex(str, Enum):
    Male = "Male"
    Female = "Female"

# Define schema for penguin features
class PenguinFeatures(BaseModel):
    bill_length_mm: float = Field(..., gt=0, description="Bill length in mm, must be positive")
    bill_depth_mm: float = Field(..., gt=0, description="Bill depth in mm, must be positive")
    flipper_length_mm: float = Field(..., gt=0, description="Flipper length in mm, must be positive")
    body_mass_g: float = Field(..., gt=0, description="Body mass in grams, must be positive")
    sex: Sex
    island: Island

    # Prevent nulls
    @field_validator("*", mode="before")
    def no_nulls(cls, v):
        if v is None:
            raise ValueError("Field cannot be null")
        return v

    # Normalize Sex 
    @field_validator("sex", mode="before")
    def normalize_sex(cls, v):
        if isinstance(v, str):
            return v.strip().capitalize()
        return v

    # Normalize Island
    @field_validator("island", mode="before")
    def normalize_island(cls, v):
        if isinstance(v, str):
            return v.strip().capitalize()
        return v
    
    # Example values for API docs
    class Config:
        json_schema_extra = {
            "example": {
                "bill_length_mm": 39.1,
                "bill_depth_mm": 18.7,
                "flipper_length_mm": 181,
                "body_mass_g": 3750,
                "sex": "male",        # can be lowercase in input, will normalize
                "island": "torgersen" # can be lowercase in input, will normalize
            }
        }
