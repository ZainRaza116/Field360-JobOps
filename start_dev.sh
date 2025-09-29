#!/bin/bash

# JobOps Development Startup Script

echo "🚀 Starting JobOps Development Environment..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first."
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if Redis is running
echo "🔍 Checking Redis connection..."
if ! redis-cli ping > /dev/null 2>&1; then
    echo "⚠️  Redis is not running. Please start Redis server:"
    echo "   brew services start redis  # On macOS"
    echo "   sudo systemctl start redis # On Linux"
    echo ""
    echo "Continuing without Redis (Celery features will be limited)..."
fi

# Run migrations
echo "🗄️  Running database migrations..."
python manage.py migrate

# Create sample data if database is empty
echo "📊 Checking for sample data..."
if [ $(python manage.py shell -c "from accounts.models import User; print(User.objects.count())") -eq 0 ]; then
    echo "📝 Creating sample data..."
    python manage.py create_sample_data
    echo "✅ Sample data created successfully!"
    echo ""
    echo "🔑 Default login credentials:"
    echo "   Admin: admin@jobops.com / admin123"
    echo "   Sales: sales@jobops.com / sales123"
    echo "   Tech:  tech1@jobops.com / tech123"
    echo ""
fi

# Create logs directory
mkdir -p logs

echo "🎯 Starting development server..."
echo "📱 API will be available at: http://localhost:8000/api/"
echo "🔧 Admin panel at: http://localhost:8000/admin/"
echo ""
echo "💡 To start Celery workers in separate terminals:"
echo "   Terminal 2: celery -A jobops worker --loglevel=info"
echo "   Terminal 3: celery -A jobops beat --loglevel=info"
echo ""

# Start Django development server
python manage.py runserver
