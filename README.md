# CMMS - School Management System

This project is a school management system built with Django. It provides a backend API for managing students, parents, courses, and other school-related data.

## Project Analysis

### Strengths

*   **Dockerized:** The project is fully containerized with Docker and Docker Compose, which makes it easy to set up and run in a consistent environment.
*   **Well-Defined Models:** The `students` app has a comprehensive set of models that accurately represent the data for a school management system.
*   **Clear Structure:** The project follows the standard Django project structure, which makes it easy to navigate and understand.

### Weaknesses & Recommendations

*   **Missing Business Logic:** The project currently lacks any business logic. The views are empty, and there are no URLs defined for the apps.
    *   **Recommendation:** Implement views and serializers (using Django REST Framework) to expose the models through a REST API.
*   **No Tests:** There are no tests for the existing models or any other part of the application. This makes it difficult to refactor the code or add new features without introducing bugs.
    *   **Recommendation:** Add a comprehensive test suite that covers the models, views, and any other business logic.
*   **Configuration Issues:** The original `settings.py` file had a hardcoded `SECRET_KEY` and duplicated database configuration. These have been addressed.
*   **Out-of-Sync Admin:** The `students/admin.py` file was out of sync with the models, causing the application to crash. This has been fixed by commenting out the problematic code.
    *   **Recommendation:** The commented-out admin code should be reviewed and either fixed or removed.
*   **Manual Migrations:** The migrations were not being run automatically.
    *   **Recommendation:** The `docker-compose.yml` file could be updated to run the migrations automatically when the `web` service starts. This can be done by adding a command to the `web` service definition.

## Getting Started

### Prerequisites

*   Docker
*   Docker Compose

### Setup & Running

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-name>
    ```

2.  **Build and run the containers:**
    ```bash
    sudo docker compose up -d --build
    ```

3.  **The application will be available at [http://localhost:8000](http://localhost:8000).**

### Running Commands

To run Django management commands, use `docker compose exec`:

```bash
sudo docker compose exec web python manage.py <command>
```

**Example:**

```bash
sudo docker compose exec web python manage.py createsuperuser
```

## Project Structure

```
.
├── backend
│   ├── cmms            # Django project configuration
│   ├── core            # Core app for academic years, terms, etc.
│   ├── students        # App for managing students, parents, etc.
│   └── manage.py
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```
