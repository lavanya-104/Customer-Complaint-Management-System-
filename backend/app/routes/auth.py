from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse,
)
from app.utils.security import (
    get_password_hash,
    verify_password,
    create_access_token,
)
from app.utils.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new customer account"
)
def register(
    req: UserRegisterRequest,
    db: Session = Depends(get_db)
):
    """Register a new customer account.
    - Role is strictly forced to customer.
    - Rejects duplicate email addresses.
    - Returns JWT access token and user profile.
    """
    try:
        resolved_name = req.resolved_full_name
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))

    # Check for existing account
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists."
        )

    # Hash password with bcrypt
    try:
        hashed = get_password_hash(req.password)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))

    # Role is strictly Customer for public registration
    new_user = User(
        full_name=resolved_name,
        email=req.email,
        hashed_password=hashed,
        role=UserRole.CUSTOMER
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Generate access token
    token = create_access_token(
        data={"sub": new_user.email, "role": new_user.role.value, "user_id": new_user.id}
    )

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(new_user)
    )

@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Log in with email and password"
)
def login(
    req: UserLoginRequest,
    db: Session = Depends(get_db)
):
    """Authenticate user credentials and issue signed JWT access token."""
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(
        data={"sub": user.email, "role": user.role.value, "user_id": user.id}
    )

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user profile"
)
def get_profile(
    current_user: User = Depends(get_current_user)
):
    """Retrieve details of the currently authenticated user."""
    return UserResponse.model_validate(current_user)
