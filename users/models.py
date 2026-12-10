import logging

from django.contrib.auth.models import User
from django.db import models
from PIL import Image

logger = logging.getLogger(__name__)


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(default="avatars/default.png", upload_to="avatars/")
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} Profile"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.avatar:
            return

        try:
            image_path = self.avatar.path
            with Image.open(image_path) as image:
                if image.height > 300 or image.width > 300:
                    image.thumbnail((300, 300))
                    image.save(image_path, format=image.format)
        except (AttributeError, OSError, ValueError):
            logger.warning("Skipped avatar resizing for profile %s", self.pk)
