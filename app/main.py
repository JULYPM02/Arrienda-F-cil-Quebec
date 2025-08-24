from fastapi import FastAPI, Depends, Request, Form, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app import models
from app.models import Usuario, Propiedad
from app.auth import get_current_user, verify_contrasena, create_access_token
from app.auth_routes import router as auth_router
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import os

# Crear las tablas
models.Base.metadata.create_all(bind=engine)

# App
app = FastAPI()
app.include_router(auth_router)

# Plantillas y archivos estáticos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "../templates"))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "../static")), name="static")

# Dependencia de base de datos
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ------------------------
# Página principal
# ------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    propiedades = db.query(Propiedad).all()
    return templates.TemplateResponse("home.html", {
        "request": request,
        "mensaje": "",
        "propiedades": propiedades
    })

# ------------------------
# Registro
# ------------------------
@app.get("/registro", response_class=HTMLResponse)
def registro_form(request: Request):
    return templates.TemplateResponse("registro.html", {"request": request})

@app.post("/registro", response_class=HTMLResponse)
def registro_user(
    request: Request,
    full_name: str = Form(...),
    email: str = Form(...),
    contrasena: str = Form(...),
    role: str = Form(...),
    db: Session = Depends(get_db)
):
    nuevo_usuario = Usuario(
        nombre=full_name,
        email=email,
        contrasena=contrasena,
        es_propietario=(role == "propietario")
    )
    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)
    return templates.TemplateResponse("home.html", {
        "request": request,
        "mensaje": f"¡Usuario {full_name} registrado exitosamente como {role}!"
    })

# ------------------------
# Login
# ------------------------
@app.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login", response_class=HTMLResponse)
def login_form_post(
    request: Request,
    email: str = Form(...),
    contrasena: str = Form(...),
    db: Session = Depends(get_db)
):
    usuario = db.query(Usuario).filter(Usuario.email == email).first()
    if not usuario or not verify_contrasena(contrasena, usuario.contrasena):
        return templates.TemplateResponse("login.html", {
            "request": request,
            "mensaje": "Correo o contraseña incorrectos"
        })

    token = create_access_token(data={"sub": str(usuario.id)})
    return templates.TemplateResponse("home.html", {
        "request": request,
        "mensaje": f"¡Bienvenido {usuario.nombre}!",
        "token": token
    })

# ------------------------
# Publicar propiedad
# ------------------------
@app.get("/listado-propiedades", response_class=HTMLResponse)
def mostrar_formulario_propiedad(request: Request):
    return templates.TemplateResponse("listado_propiedades.html", {"request": request})

@app.post("/listado-propiedades", response_class=HTMLResponse)
def publicar_propiedad(
    request: Request,
    titulo: str = Form(...),
    descripcion: str = Form(None),
    ciudad: str = Form(...),
    barrio: str = Form(None),
    direccion: str = Form(None),
    precio: float = Form(...),
    tipo: str = Form(None),
    amueblado: bool = Form(False),
    habitaciones: int = Form(None),
    banos: int = Form(None),
    cerca_transporte: bool = Form(False),
    cerca_escuelas: bool = Form(False),
    servicios_para_inmigrantes: bool = Form(False),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    if not current_user.es_propietario:
        return templates.TemplateResponse("home.html", {
            "request": request,
            "mensaje": "Solo los propietarios pueden publicar propiedades."
        })

    nueva_propiedad = Propiedad(
        titulo=titulo,
        descripcion=descripcion,
        ciudad=ciudad,
        barrio=barrio,
        direccion=direccion,
        precio=precio,
        tipo=tipo,
        amueblado=amueblado,
        habitaciones=habitaciones,
        banos=banos,
        cerca_transporte=cerca_transporte,
        cerca_escuelas=cerca_escuelas,
        servicios_para_inmigrantes=servicios_para_inmigrantes,
        propietario_id=current_user.id
    )
    db.add(nueva_propiedad)
    db.commit()
    db.refresh(nueva_propiedad)

    return templates.TemplateResponse("home.html", {
        "request": request,
        "mensaje": f"Propiedad '{titulo}' publicada exitosamente."
    })
# --------------
# Nueva Propiedad

@app.get("/nueva-propiedad", response_class=HTMLResponse)
def formulario_propiedad(request: Request):
    return templates.TemplateResponse("nueva_propiedad.html", {"request": request})

@app.post("/nueva-propiedad")
def crear_propiedad(
    titulo: str = Form(...),
    descripcion: str = Form(...),
    ciudad: str = Form(...),
    barrio: str = Form(...),
    precio: float = Form(...),
    tipo: str = Form(...),
    habitaciones: int = Form(...),
    banos: int = Form(...),
    amueblado: bool = Form(False),
    cerca_transporte: bool = Form(False),
    cerca_escuelas: bool = Form(False),
    servicios_para_inmigrantes: bool = Form(False),
    propietario_id: int = Form(...),
    db: Session = Depends(get_db)
):
    nueva_propiedad = Propiedad(
        titulo=titulo,
        descripcion=descripcion,
        ciudad=ciudad,
        barrio=barrio,
        precio=precio,
        tipo=tipo,
        habitaciones=habitaciones,
        banos=banos,
        amueblado=amueblado,
        cerca_transporte=cerca_transporte,
        cerca_escuelas=cerca_escuelas,
        servicios_para_inmigrantes=servicios_para_inmigrantes,
        propietario_id=propietario_id
    )
    db.add(nueva_propiedad)
    db.commit()
    return {"mensaje": "Propiedad creada exitosamente"}
# --------------

# ------------------------
# Ver propiedad (detalle)
# ------------------------
@app.get("/propiedad/{propiedad_id}", response_class=HTMLResponse)
def ver_propiedad(
    propiedad_id: int,
    request: Request,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    propiedad = db.query(Propiedad).filter(Propiedad.id == propiedad_id).first()
    if not propiedad:
        raise HTTPException(status_code=404, detail="Propiedad no encontrada")

    es_dueno = usuario and propiedad.propietario_id == usuario.id
    return templates.TemplateResponse("detalle_propiedad.html", {
        "request": request,
        "propiedad": propiedad,
        "es_dueno": es_dueno
    })

# ------------------------
# Editar propiedad
# ------------------------
@app.get("/editar-propiedad/{propiedad_id}", response_class=HTMLResponse)
def editar_propiedad_form(
    propiedad_id: int,
    request: Request,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    propiedad = db.query(Propiedad).filter(Propiedad.id == propiedad_id).first()

    if not propiedad or propiedad.propietario_id != usuario.id:
        raise HTTPException(status_code=403, detail="No autorizado para editar esta propiedad.")

    return templates.TemplateResponse("editar_propiedad.html", {
        "request": request,
        "propiedad": propiedad
    })

@app.post("/editar-propiedad/{propiedad_id}", response_class=HTMLResponse)
def editar_propiedad(
    propiedad_id: int,
    request: Request,
    titulo: str = Form(...),
    descripcion: str = Form(None),
    ciudad: str = Form(...),
    barrio: str = Form(None),
    direccion: str = Form(None),
    precio: float = Form(...),
    tipo: str = Form(None),
    amueblado: bool = Form(False),
    habitaciones: int = Form(None),
    banos: int = Form(None),
    cerca_transporte: bool = Form(False),
    cerca_escuelas: bool = Form(False),
    servicios_para_inmigrantes: bool = Form(False),
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    propiedad = db.query(Propiedad).filter(Propiedad.id == propiedad_id).first()

    if not propiedad or propiedad.propietario_id != usuario.id:
        raise HTTPException(status_code=403, detail="No autorizado.")

    propiedad.titulo = titulo
    propiedad.descripcion = descripcion
    propiedad.ciudad = ciudad
    propiedad.barrio = barrio
    propiedad.direccion = direccion
    propiedad.precio = precio
    propiedad.tipo = tipo
    propiedad.amueblado = amueblado
    propiedad.habitaciones = habitaciones
    propiedad.banos = banos
    propiedad.cerca_transporte = cerca_transporte
    propiedad.cerca_escuelas = cerca_escuelas
    propiedad.servicios_para_inmigrantes = servicios_para_inmigrantes

    db.commit()

    return templates.TemplateResponse("detalle_propiedad.html", {
        "request": request,
        "propiedad": propiedad,
        "es_dueno": True,
        "mensaje": "Propiedad actualizada correctamente."
    })

# ------------------------
# Ruta protegida de prueba
# ------------------------
@app.get("/ruta-protegida")
def ruta_protegida(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    return {"mensaje": f"Hola, {usuario.nombre}. Estás autenticado."}

