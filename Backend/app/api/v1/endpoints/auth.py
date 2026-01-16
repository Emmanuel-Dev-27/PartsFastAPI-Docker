from datetime import timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import select, Session

from app.db.session import get_session
from app.db.models.auth import User, UserCreate, UserRead, UserRole, UserUpdate
from app.auth.security import verify_password, create_access_token, get_password_hash, get_current_user, RoleChecker

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead)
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


@router.get("/me", response_model=UserRead)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/users", response_model=List[UserRead])
async def read_users(
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    users = session.exec(select(User)).all()
    return users


@router.post("/users", response_model=UserRead)
async def create_user_admin(
    user_in: UserCreate, 
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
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


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int, 
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    session.delete(user)
    session.commit()
    return None


@router.patch("/users/{user_id}", response_model=UserRead)
async def update_user(
    user_id: int, 
    user_in: UserUpdate, 
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    user_data = user_in.model_dump(exclude_unset=True)
    if "password" in user_data and user_data["password"]:
        user_data["hashed_password"] = get_password_hash(user_data.pop("password"))
    elif "password" in user_data:
        user_data.pop("password")
        
    for key, value in user_data.items():
        setattr(user, key, value)
        
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
