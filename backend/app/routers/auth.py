"""
Endpoints de autenticación y gestión de sesión con cookies HttpOnly/SameSite en Mis Finanzas.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserResponse, Token, UserLogin
from app.auth import hash_password, verify_password, create_access_token, get_current_user
from app.config import settings

router = APIRouter(prefix="/api/auth", tags=["Autenticación"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_in: UserCreate, db: Session = Depends(get_db)):
    """
    Registra un nuevo usuario aplicando las reglas de seguridad y fortaleza de contraseña.
    """
    existing_user = db.query(User).filter(User.username == user_in.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El nombre de usuario ya está registrado."
        )

    hashed_pwd = hash_password(user_in.password)
    new_user = User(
        username=user_in.username,
        password_hash=hashed_pwd
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
def login(user_credentials: UserLogin, response: Response, db: Session = Depends(get_db)):
    """
    Autentica al usuario, genera el Token JWT y setea la Cookie segura HttpOnly/SameSite=Lax.
    """
    user = db.query(User).filter(User.username == user_credentials.username).first()
    if not user or not verify_password(user_credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.username})

    # Fijar cookie segura HTTPOnly y SameSite=Lax contra XSS y CSRF
    max_age_seconds = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    response.set_cookie(
        key=settings.COOKIE_NAME,
        value=access_token,
        httponly=True,
        samesite="lax",
        max_age=max_age_seconds,
        path="/",
        secure=False  # Cambiar a True en producción con HTTPS
    )

    return Token(access_token=access_token, token_type="bearer", username=user.username)


@router.post("/login/form", response_model=Token)
def login_form(response: Response, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Soporte para OAuth2PasswordRequestForm (compatible con Swagger UI) con Cookie HttpOnly.
    """
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.username})

    max_age_seconds = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    response.set_cookie(
        key=settings.COOKIE_NAME,
        value=access_token,
        httponly=True,
        samesite="lax",
        max_age=max_age_seconds,
        path="/"
    )

    return Token(access_token=access_token, token_type="bearer", username=user.username)


@router.post("/logout")
def logout(response: Response):
    """
    Cierra la sesión eliminando la cookie de autenticación HttpOnly.
    """
    response.delete_cookie(key=settings.COOKIE_NAME, path="/")
    return {"message": "Sesión cerrada correctamente."}


@router.get("/me", response_model=UserResponse)
def read_current_user(current_user: User = Depends(get_current_user)):
    """
    Retorna la información del usuario autenticado actualmente.
    """
    return current_user
