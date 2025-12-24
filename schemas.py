from pydantic import BaseModel, EmailStr, Field


class SignupSchema(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=30)
    last_name: str = Field(..., min_length=2, max_length=30)
    company_name: str = Field(..., max_length=50)
    email_address: EmailStr
    mobile_number: str = Field(..., pattern=r"^\d{10}$")
    password_main: str = Field(..., min_length=8, max_length=20)


class LoginSchema(BaseModel):
    email_address: EmailStr
    password_main: str = Field(..., min_length=8, max_length=20)
