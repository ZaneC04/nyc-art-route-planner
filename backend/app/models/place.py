"""backend/app/models/place.py: `places` table (the art on the map).

STATUS: BUILT (Nov 16). Filled by `python -m ingest.run_ingest`: 765 permanent art places (Nov 18).

One row per artwork. Written ONLY by the ingestion scripts (backend/ingest/); the API only reads it.

class `Place(Base)`, __tablename__ = "places"
    place_id      integer, primary key
    title         string, NOT NULL                  <- inventory "Title"
    artist        string, nullable                  <- "First Middle Last"; NULL (not the text "NULL") when unknown
    description   text, nullable                    <- composed by ingest/inventory.py from type, material, date, location
    image_url     string, nullable                  <- neither NYC source has images; stays NULL in the MVP
    geom          Geometry("POINT", srid=4326), NOT NULL   <- (lng, lat). NOTE ORDER: PostGIS wants lng first!
    source        string, NOT NULL                  <- "nyc_pdc_inventory" (stretch: "nyc_parks_temporary_art")
    source_id     string, NOT NULL                  <- sha1 hash of title+address+lat+lng (the CSV has no id column)
    borough       string, NOT NULL                  <- Manhattan/Brooklyn/Queens/Bronx/Staten Island or "Multiple boroughs"
    artwork_type  string, nullable                  <- inventory "Artwork Type1"
    is_temporary  boolean, NOT NULL, server default false
    installed_on  date, nullable                    <- temporary art only (stretch); NULL for all current rows
    removed_on    date, nullable                    <- temporary art only (stretch); NULL for all current rows

Constraints / indexes (all in migration 3630a67b3ab6):
    UNIQUE (source, source_id)  `uq_places_source_source_id`: lets ingestion upsert, so re-runs never duplicate
    GiST index on geom          `idx_places_geom`: created automatically by GeoAlchemy2 (spatial_index defaults to
                                True). Don't add it by hand in a migration or it is created twice and fails.

"On view now" rule (applied at QUERY time in services/places_query.py, not at ingest):
    NOT is_temporary  OR  (installed_on <= today AND (removed_on IS NULL OR removed_on >= today))
    All current rows are permanent, so every place is always "on view".

STRETCH: temporary art (ingest/temporary_art.py), Percent for Art, The Met reuse this table via a new `source` value.
"""
from geoalchemy2 import Geometry
from geoalchemy2.elements import WKBElement
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
from datetime import date
from sqlalchemy import String, Text, Date, UniqueConstraint, text

class Place(Base):
  __tablename__ = "places"
  __table_args__ = (UniqueConstraint("source", "source_id", name="uq_places_source_source_id"),)


  place_id: Mapped[int] = mapped_column(primary_key=True)
  title: Mapped[str] = mapped_column(String)
  artist: Mapped[str | None] = mapped_column(String)
  description: Mapped[str | None] = mapped_column(Text)
  image_url: Mapped[str | None] = mapped_column(String)
  geom: Mapped[WKBElement] = mapped_column(Geometry("POINT", srid=4326))
  source: Mapped[str] = mapped_column(String)
  source_id: Mapped[str] = mapped_column()
  borough: Mapped[str] = mapped_column(String)
  artwork_type: Mapped[str | None]
  is_temporary: Mapped[bool] = mapped_column(server_default=text("false"))
  installed_on: Mapped[date | None] = mapped_column(Date)
  removed_on: Mapped[date | None] = mapped_column(Date)
