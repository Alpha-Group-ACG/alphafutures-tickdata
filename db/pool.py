from sqlalchemy import create_engine

DATABASE_URL = "postgresql://alphatraderdba:Vo5fB(]p1F5~Pvy.E+Ds@13.134.49.33:5532/postgres"

connection_pool = create_engine(DATABASE_URL, pool_size=10, max_overflow=20)
