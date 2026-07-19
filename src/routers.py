from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from src.database import get_db
from src.models import Document
from src.schemas import DocumentResponse
from src.search_index import search_document_ids, deindex_document

router = APIRouter(prefix="/api/v1")

@router.get("/search", response_model=List[DocumentResponse])
async def search_documents(query: str = Query(..., min_length=1), db: AsyncSession = Depends(get_db)):
    matching_ids = await search_document_ids(query_text=query, limit=100)
    if not matching_ids:
        return []
    
    stmt = (
        select(Document)
        .where(Document.id.in_(matching_ids))
        .order_by(Document.created_date.desc())
        .limit(20)
    )
    result = await db.execute(stmt)
    return result.scalars().all()

@router.delete("/document/{id}", status_code=204)
async def delete_document(id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(Document).where(Document.id == id)
    result = await db.execute(stmt)
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
        
    await db.delete(document)
    await db.commit()
    
    await deindex_document(doc_id=id)
    return
