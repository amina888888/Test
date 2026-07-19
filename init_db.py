import asyncio
import csv
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.future import select

from src.config import settings
from src.models import Document, Base
from src.search_index import index_document, init_es_index

async def populate_db(csv_path: str = "documents.csv"):
    engine = create_async_engine(settings.DATABASE_URL)
    AsyncSessionLocal = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
        
    await init_es_index()
    
    async with AsyncSessionLocal() as session:
        try:
            with open(csv_path, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    rubrics_raw = row['rubrics'].strip("[]").replace("'", "").split(",")
                    rubrics = [r.strip() for r in rubrics_raw if r.strip()]
                    
                    doc = Document(
                        rubrics=rubrics,
                        text=row['text'],
                        created_date=datetime.strptime(row['created_date'], "%Y-%m-%d %H:%M:%S")
                    )
                    session.add(doc)
                
                await session.commit()
                
                result = await session.execute(select(Document))
                for doc in result.scalars().all():
                    await index_document(doc_id=doc.id, text=doc.text)
                    
                print("Data initialized successfully.")
        except FileNotFoundError:
            print(f"File {csv_path} not found. Generating demo data...")
            create_demo_csv(csv_path)

def create_demo_csv(path: str):
    with open(path, mode='w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['rubrics', 'text', 'created_date'])
        writer.writerow(["['Tech', 'Python']", "FastAPI is a modern web framework for building APIs.", "2026-07-19 12:00:00"])
        writer.writerow(["['DB', 'Search']", "Elasticsearch provides scalable search.", "2026-07-18 15:30:00"])

if __name__ == "__main__":
    asyncio.run(populate_db())
