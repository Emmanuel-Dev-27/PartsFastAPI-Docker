from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import select

from app.db.session import get_session
from app.db.models.auth import User, UserCreate, UserRole
from app.auth.security import verify_password, create_access_token, get_password_hash

from sqlmodel import Session

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=User)
async def register_user(user_in: UserCreate, session: Session = Depends(get_session)):
    statement = select(User).where(User.username == user_in.username)
    found = session.exec(statement).first()
    if found:
        raise HTTPException(status_code=400, detail="El nombre de usuario ya existe")

    hashed = get_password_hash(user_in.password)
    user = User(
        username=user_in.username, 
        email=user_in.email, 
        full_name=user_in.full_name or None, 
        hashed_password=hashed,
        role=user_in.role or UserRole.VENDEDOR
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
):
    statement = select(User).where(User.username == form_data.username)
    user = session.exec(statement).first()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.username}, expires_delta=timedelta(minutes=60))
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/users", response_model=list[User])
async def read_users(session: Session = Depends(get_session)):
    users = session.exec(select(User)).all()
    return users
