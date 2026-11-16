"""backend/app/models/place.py: `places` table (the art on the map).

One row per artwork/installation. Filled ONLY by the ingestion scripts (backend/ingest/);
the API never writes to this table, it only reads it.

TO BUILD: class `Place(Base)`, __tablename__ = "places"
    id            integer, primary key
    name          string, NOT NULL                  <- inventory "Title" / temp art "Title"
    artist        string, nullable                  <- "First Last"; null when the source says NULL
    description   text, nullable                    <- composed from type, material, date, etc.
    image_url     string, nullable                  <- neither NYC source has images; stays null in MVP
    geom          Geometry("POINT", srid=4326), NOT NULL   <- (lon, lat). NOTE ORDER: PostGIS wants lon first!
    source        string, NOT NULL                  <- "nyc_pdc_inventory" | "nyc_parks_temporary_art"
    source_id     string, NOT NULL                  <- inventory has NO id column: a hash of title+address (see ingest/inventory.py)
    borough       string, nullable                  <- Manhattan/Brooklyn/Queens/Bronx/Staten Island
    artwork_type  string, nullable                  <- inventory "Artwork Type1" / temp art "Project Type"
    is_temporary  boolean, NOT NULL, default false
    installed_on  date, nullable                    <- temporary art only
    removed_on    date, nullable                    <- temporary art only; used to hide expired items

  Constraints / indexes:
    UNIQUE (source, source_id)      -> makes ingestion idempotent (re-running updates, never duplicates)
    GiST index on geom              -> required for fast ST_DWithin / distance queries
                                       (add via Index(..., postgresql_using="gist"))

  "On view now" rule (used by services/places_query.py):
    not is_temporary  OR  (installed_on <= today AND (removed_on IS NULL OR removed_on >= today))

  STRETCH: more sources (Percent for Art, Met) reuse this same table via a new `source` value.
"""
