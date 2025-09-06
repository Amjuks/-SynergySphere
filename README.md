# SynergySphere – Advanced Team Collaboration Platform

SynergySphere is a simple yet advanced platform for team collaboration and project management.

## Quick Start (Docker)

1. Create a `.env` file in the project root with the following sample content:
   ```env
   DEBUG=0
   POSTGRES_DB=synergydb
   POSTGRES_USER=synergyuser
   POSTGRES_PASSWORD=supersecurepass
   POSTGRES_HOST=db
   POSTGRES_PORT=5432
   ALLOWED_HOSTS=*
   ```
2. Build and start the app:
   ```sh
   docker-compose up --build
   ```
3. Access the app at [http://localhost:8000](http://localhost:8000)

---
