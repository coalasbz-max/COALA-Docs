
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase_client import supabase

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    token = credentials.credentials

    # Vérifier le jeton auprès de Supabase Auth
    try:
        response = supabase.auth.get_user(token)
        user = response.user
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Session invalide ou expirée."
        )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Utilisateur non authentifié."
        )

    # Récupérer le profil et le rôle
    try:
        profile_response = (
            supabase.table("profiles")
            .select("role, is_active")
            .eq("id", user.id)
            .single()
            .execute()
        )
        profile = profile_response.data

    except Exception as e:
        print("ERREUR LECTURE PROFIL SUPABASE :", repr(e))
        raise HTTPException(
            status_code=403,
            detail="Profil introuvable ou accès refusé."
        )

    if not profile or not profile.get("is_active"):
        raise HTTPException(
            status_code=403,
            detail="Compte désactivé."
        )

    return {
        "user": user,
        "profile": profile
    }


def get_current_admin(
    current=Depends(get_current_user)
):
    # Vérifier que l'utilisateur est administrateur
    if current["profile"].get("role") != "admin":
        raise HTTPException(
            status_code=403,
            detail="Accès réservé à l'administrateur."
        )

    return current["user"]


def get_accessible_category_ids(current):
    """
    Retourne les catégories accessibles à l'utilisateur connecté.
    """

    user = current["user"]
    role = current["profile"].get("role")

    if role in ["admin", "direction"]:
        response = (
            supabase.table("categories")
            .select("id")
            .execute()
        )

        return [category["id"] for category in response.data]

    if role == "service":
        response = (
            supabase.table("profile_categories")
            .select("category_id")
            .eq("profile_id", user.id)
            .execute()
        )

        return [item["category_id"] for item in response.data]

    raise HTTPException(
        status_code=403,
        detail="Rôle utilisateur non autorisé."
    )
