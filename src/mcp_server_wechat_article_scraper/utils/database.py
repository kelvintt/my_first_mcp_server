import os
from sqlalchemy import create_engine, Column, String, Text, DateTime, Integer, Boolean
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime

Base = declarative_base()

class OfficialAccount(Base):
    __tablename__ = 'official_accounts'
    biz_id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    last_scraped = Column(DateTime, nullable=True)
    article_count = Column(Integer, default=0)

    def __repr__(self):
        return f"<OfficialAccount(biz_id='{self.biz_id}', name='{self.name}')>"

class Article(Base):
    __tablename__ = 'articles'
    article_id = Column(String, primary_key=True, index=True)
    biz_id = Column(String, index=True, nullable=False)
    title = Column(String, nullable=False)
    author = Column(String, nullable=True)
    publish_date = Column(DateTime, nullable=False)
    url = Column(String, nullable=False)
    content_html = Column(Text, nullable=False)
    content_markdown = Column(Text, nullable=True)
    scraped_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Article(title='{self.title}', biz_id='{self.biz_id}')>"

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.engine = create_engine(f'sqlite:///{db_path}')
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def get_session(self):
        return self.Session()

# Global database manager instance
db_manager: Optional[DatabaseManager] = None

def initialize_db(data_dir: str):
    global db_manager
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    db_path = os.path.join(data_dir, 'wechat_scraper.db')
    db_manager = DatabaseManager(db_path)
    print(f"Database initialized at: {db_path}")

def get_db_session():
    if db_manager is None:
        raise RuntimeError("Database not initialized. Call initialize_db() first.")
    return db_manager.get_session()