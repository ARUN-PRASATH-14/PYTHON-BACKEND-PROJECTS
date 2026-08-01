from app.utils.helpers import generate_conversation_id
from app.utils.validators import validate_uploaded_file
from app.auth.password import hash_password, verify_password
from app.auth.jwt import create_access_token, decode_access_token
from fastapi import HTTPException

def test_deterministic_conversation_id():
    assert generate_conversation_id("Arun", "Rahul") == "arun_rahul"
    assert generate_conversation_id("rahul", "arun") == "arun_rahul"
    assert generate_conversation_id("  ARUN ", "rahul  ") == "arun_rahul"
    print("[OK] Conversation ID deterministic test PASSED")

def test_file_security_validation():
    # Allowed
    assert validate_uploaded_file("test.py", 500) == "py"
    assert validate_uploaded_file("photo.PNG", 500) == "png"
    assert validate_uploaded_file("doc.pdf", 500) == "pdf"

    # Forbidden executables
    try:
        validate_uploaded_file("virus.exe", 500)
        assert False, "Should have rejected .exe"
    except HTTPException as e:
        assert "strictly prohibited" in str(e.detail)

    # Forbidden audio/video
    try:
        validate_uploaded_file("song.mp3", 500)
        assert False, "Should have rejected .mp3"
    except HTTPException as e:
        assert "strictly prohibited" in str(e.detail)

    print("[OK] File security validation test PASSED")

def test_password_hashing():
    raw_pass = "SecurePass2026!"
    hashed = hash_password(raw_pass)
    assert verify_password(raw_pass, hashed) is True
    assert verify_password("WrongPass", hashed) is False
    print("[OK] Password hashing test PASSED")

def test_jwt_auth():
    payload = {"sub": "test_user_arun"}
    token = create_access_token(payload)
    decoded = decode_access_token(token)
    assert decoded["sub"] == "test_user_arun"
    print("[OK] JWT token verification test PASSED")

if __name__ == "__main__":
    test_deterministic_conversation_id()
    test_file_security_validation()
    test_password_hashing()
    test_jwt_auth()
    print("\nALL VERIFICATION TESTS COMPLETED SUCCESSFULLY!")
