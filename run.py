from app import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 60)
    print("  🚀 NexusPOS Enterprise - Starting Server")
    print("=" * 60)
    print("  URL: http://localhost:5000")
    print("  Default Login:")
    print("    Admin:   admin / admin123")
    print("    Manager: manager / manager123")
    print("    Staff:   staff / staff123")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
