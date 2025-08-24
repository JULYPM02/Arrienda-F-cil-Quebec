from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text, Numeric, TIMESTAMP
from sqlalchemy.orm import relationship
from .database import Base

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    contrasena = Column(String, nullable=False)
    es_propietario = Column(Boolean, default=False)

    propiedades = relationship("Propiedad", back_populates="propietario")

class Propiedad(Base):
    __tablename__ = "propiedades"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String, nullable=False)
    descripcion = Column(Text, nullable=True)
    ciudad = Column(String, nullable=True)
    barrio = Column(String, nullable=True)
    precio = Column(Numeric, nullable=True)
    tipo = Column(String, nullable=True)
    habitaciones = Column(Integer, nullable=True)
    banos = Column(Integer, nullable=True)
    amueblado = Column(Boolean, default=False)
    cerca_transporte = Column(Boolean, default=False)
    cerca_escuelas = Column(Boolean, default=False)
    servicios_para_inmigrantes = Column(Boolean, default=False)
    propietario_id = Column(Integer, ForeignKey("usuarios.id"))

    propietario = relationship("Usuario", back_populates="propiedades")


    

