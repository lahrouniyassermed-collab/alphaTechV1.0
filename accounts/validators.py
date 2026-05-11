from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _
import re
import os
from PIL import Image


def validate_password_strength(value):
    """
    Valide la force du mot de passe.
    - Au moins 8 caractères
    - Au moins une lettre majuscule
    - Au moins une lettre minuscule
    - Au moins un chiffre
    - Au moins un caractère spécial
    """
    if len(value) < 8:
        raise ValidationError(_('Le mot de passe doit contenir au moins 8 caractères.'))

    if not re.search(r'[A-Z]', value):
        raise ValidationError(_('Le mot de passe doit contenir au moins une lettre majuscule.'))

    if not re.search(r'[a-z]', value):
        raise ValidationError(_('Le mot de passe doit contenir au moins une lettre minuscule.'))

    if not re.search(r'\d', value):
        raise ValidationError(_('Le mot de passe doit contenir au moins un chiffre.'))

    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', value):
        raise ValidationError(_('Le mot de passe doit contenir au moins un caractère spécial.'))


def validate_phone_number(value):
    """
    Valide le format du numéro de téléphone marocain.
    Accepte les formats: +212XXXXXXXXX ou 0XXXXXXXXX
    """
    pattern = r'^(\+212|0)[5-7]\d{8}$'
    if not re.match(pattern, value):
        raise ValidationError(_('Numéro de téléphone invalide. Utilisez le format +212XXXXXXXXX ou 0XXXXXXXXX.'))


def validate_username(value):
    """
    Valide le nom d'utilisateur.
    - Lettres, chiffres et underscores uniquement
    - 3 à 30 caractères
    """
    if not re.match(r'^[a-zA-Z0-9_]{3,30}$', value):
        raise ValidationError(_('Le nom d\'utilisateur doit contenir uniquement des lettres, chiffres et underscores (3-30 caractères).'))


def valider_image(fichier):
    """
    Valide le fichier image uploadé (photo de l'employé).
    - Taille max: 2 Mo
    - Extensions autorisées: .jpg, .jpeg, .png, .webp
    - Vérifie que c'est une vraie image
    """
    if fichier.size > 2 * 1024 * 1024:
        raise ValidationError("L'image ne doit pas dépasser 2 Mo.")
    
    extensions_autorisees = ['.jpg', '.jpeg', '.png', '.webp']
    ext = os.path.splitext(fichier.name)[1].lower()
    if ext not in extensions_autorisees:
        raise ValidationError(f"Extension non autorisée. Utilisez : {', '.join(extensions_autorisees)}")
    
    try:
        img = Image.open(fichier)
        if img.format.lower() not in ['jpeg', 'png', 'webp']:
            raise ValidationError("Format d'image non supporté.")
    except Exception:
        raise ValidationError("Fichier invalide ou corrompu.")