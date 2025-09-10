from pydantic import BaseModel, Field
from typing import List, Optional

# AddressID: 6 digits L1 code, 2 digits color code, 3 digits size code and 3 digits pattern length code seperated with hyphen expected
class Product(BaseModel):
    l1Id: str
    name: str
    colors: List[dict]
    sizes: List[dict]
    plds: List[dict]
    main_image_url: str = Field(..., alias="mainImageUrl")

class StoreStock(BaseModel):
    storeName: str
    status: str  # ("Available", "Low Stock", "Not Available")

class VariantStock(BaseModel):
    color: str
    size: str
    stock_info: List[StoreStock] = Field(..., alias="stockInfo")