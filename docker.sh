#!/bin/bash

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null && ! command -v docker &> /dev/null; then
    print_error "Docker is not installed or not in PATH"
    exit 1
fi
# Use docker compose (v2) if available, otherwise docker-compose (v1)
if docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    DOCKER_COMPOSE="docker-compose"
fi
case "$1" in
    build)
        print_info "Building Docker images..."
        $DOCKER_COMPOSE build
        print_info "✅ Build complete!"
        ;;
    
    up)
        print_info "Starting services..."
        $DOCKER_COMPOSE up -d
        print_info "✅ Services started!"
        print_info "Backend API: http://localhost:8000"
        print_info "Frontend: http://localhost:3000"
        print_warn "Note: Make sure to run './docker.sh ingest' first to load documents!"
        ;;
    
    down)
        print_info "Stopping services..."
        $DOCKER_COMPOSE down
        print_info "✅ Services stopped!"
        ;;
    
    ingest)
        print_info "Starting ingestion process..."
        
        # Check if backend container exists and is running
        if ! docker ps | grep -q rag-backend; then
            print_warn "Backend container is not running. Starting it..."
            $DOCKER_COMPOSE up -d backend
            print_info "Waiting for backend to be ready..."
            sleep 5
        fi
        
        # Run ingestion script in backend container (Chroma-only)
        docker exec -it rag-backend python -m scripts.ingest \
            --data-dir /app/data \
            --persist-dir /app/vector_store
        
        print_info "✅ Ingestion complete!"
        ;;
    
    logs)
        if [ -z "$2" ]; then
            print_info "Showing logs for all services..."
            $DOCKER_COMPOSE logs -f
        else
            print_info "Showing logs for service: $2"
            $DOCKER_COMPOSE logs -f "$2"
        fi
        ;;
    
    restart)
        print_info "Restarting services..."
        $DOCKER_COMPOSE restart
        print_info "✅ Services restarted!"
        ;;
    
    clean)
        print_warn "This will remove all containers, volumes, and images. Are you sure? (y/N)"
        read -r response
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            print_info "Cleaning up..."
            $DOCKER_COMPOSE down -v --rmi all
            print_info "✅ Cleanup complete!"
        else
            print_info "Cleanup cancelled."
        fi
        ;;
    
    status)
        print_info "Service status:"
        $DOCKER_COMPOSE ps
        ;;
    
    shell)
        if [ -z "$2" ]; then
            SERVICE="backend"
        else
            SERVICE="$2"
        fi
        print_info "Opening shell in $SERVICE container..."
        docker exec -it "rag-$SERVICE" /bin/bash || docker exec -it "rag-$SERVICE" /bin/sh
        ;;
    
    *)
        echo "Usage: $0 {build|up|down|ingest|logs|restart|clean|status|shell}"
        echo ""
        echo "Commands:"
        echo "  build    - Build Docker images"
        echo "  up       - Start all services"
        echo "  down     - Stop all services"
        echo "  ingest   - Run document ingestion"
        echo "  logs     - Show logs (optionally: logs [service])"
        echo "  restart  - Restart all services"
        echo "  clean    - Remove all containers, volumes, and images"
        echo "  status   - Show service status"
        echo "  shell    - Open shell in container (optionally: shell [backend|frontend])"
        exit 1
        ;;
esac

