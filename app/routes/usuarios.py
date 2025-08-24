from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import database, models, schemas
from app.auth import hash_contrasena, verify_contrasena, create_access_token

router = APIRouter()

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register", response_model=schemas.UserOut)
def register_usuario(usuario: schemas.UsuarioCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.Usuario).filter(models.Usuario.email == usuario.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="El email ya está registrado.")
    
    hashed = hash_contrasena(usuario.contrasena)
    new_user = models.Usuario(
        nombre=usuario.full_name,  # <- nombre en el modelo
        email=usuario.email,
        contrasena=hashed,         # <- contrasena en el modelo
        es_propietario=True if usuario.role == "propietario" else False
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login")
def login_user(login_data: schemas.LoginData, db: Session = Depends(get_db)):
    user = db.query(models.Usuario).filter(models.Usuario.email == login_data.email).first()
    if not user or not verify_contrasena(login_data.contrasena, user.contrasena):
        raise HTTPException(status_code=401, detail="Credenciales inválidas.")
    
    token = create_access_token(data={"sub": user.email, "id": user.id})
    return {"access_token": token, "token_type": "bearer"}
