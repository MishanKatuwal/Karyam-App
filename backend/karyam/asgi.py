import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import messages_app.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'karyam.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            messages_app.routing.websocket_urlpatterns
        )
    ),
})