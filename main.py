from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import models, schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Todo API",
    description="Görev yönetimi için basit bir REST API.",
    version="1.0.0"
)


@app.get("/todos", response_model=List[schemas.TodoOut], summary="Tüm görevleri listele")
def get_todos(
    completed: Optional[bool] = Query(None, description="True = tamamlananlar, False = bekleyenler"),
    db: Session = Depends(get_db)
):
    query = db.query(models.Todo)
    if completed is not None:
        query = query.filter(models.Todo.completed == completed)
    return query.order_by(models.Todo.created_at.desc()).all()


@app.get("/todos/{todo_id}", response_model=schemas.TodoOut, summary="Tek görev getir")
def get_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Görev bulunamadı.")
    return todo


@app.post("/todos", response_model=schemas.TodoOut, status_code=201, summary="Yeni görev ekle")
def create_todo(payload: schemas.TodoCreate, db: Session = Depends(get_db)):
    todo = models.Todo(title=payload.title, description=payload.description)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@app.patch("/todos/{todo_id}", response_model=schemas.TodoOut, summary="Görevi güncelle")
def update_todo(todo_id: int, payload: schemas.TodoUpdate, db: Session = Depends(get_db)):
    todo = db.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Görev bulunamadı.")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(todo, field, value)

    db.commit()
    db.refresh(todo)
    return todo


@app.delete("/todos/{todo_id}", status_code=204, summary="Görevi sil")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Görev bulunamadı.")
    db.delete(todo)
    db.commit()


@app.get("/", summary="API bilgisi")
def root():
    return {
        "mesaj": "Todo API çalışıyor.",
        "dokümantasyon": "/docs"
    }
