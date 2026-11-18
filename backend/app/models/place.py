"""backend/app/models/place.py: `places` table (the art on the map).

One row per artwork/installation. Filled ONLY by the ingestion scripts (backend/ingest/);
the API never writes to this table, it only reads it.

TO BUILD: class `Place(Base)`, __tablename__ = "places"
    place_id      integer, primary key
    title         string, NOT NULL                  <- inventory "Title" / temp art "Title" (same word, by design)
    artist        string, nullable                  <- "First Last"; null when the source says NULL
    description   text, nullable                    <- composed from type, material, date, etc.
    image_url     string, nullable                  <- neither NYC source has images; stays null in MVP
    geom          Geometry("POINT", srid=4326), NOT NULL   <- (lon, lat). NOTE ORDER: PostGIS wants lon first!
    source        string, NOT NULL                  <- "nyc_pdc_inventory" | "nyc_parks_temporary_art"
    source_id     string, NOT NULL                  <- inventory has NO id column: a hash of title+address (see ingest/inventory.py)
    borough       string, NOT NULL                  <- Manhattan/Brooklyn/Queens/Bronx/Staten Island, or
                                                       "Multiple boroughs" (see ingest/clean.normalize_borough).
                                                       Checked 2026-11-16: no blanks in either source.
    artwork_type  string, nullable                  <- inventory "Artwork Type1" / temp art "Project Type"
    is_temporary  boolean, NOT NULL, default false
    installed_on  date, nullable                    <- temporary art only
    removed_on    date, nullable                    <- temporary art only; used to hide expired items

  Constraints / indexes:
    UNIQUE (source, source_id)      -> makes ingestion idempotent (re-running updates, never duplicates)
    GiST index on geom              -> required for fast ST_DWithin / distance queries.
                                       GeoAlchemy2's Geometry column creates one AUTOMATICALLY
                                       (spatial_index=True is the default), named idx_places_geom.
                                       Just confirm it appears in the migration; no manual Index needed.

  "On view now" rule (used by services/places_query.py):
    not is_temporary  OR  (installed_on <= today AND (removed_on IS NULL OR removed_on >= today))

  STRETCH: more sources (Percent for Art, Met) reuse this same table via a new `source` value.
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
