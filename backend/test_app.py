"""
Suite de Auditoría y Verificación de Seguridad para Mis Finanzas.
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_security_audit():
    print("=== 1. Prueba de Fortaleza de Contraseña en Registro ===")
    
    # 1.1 Contraseña débil (< 8 caracteres)
    res_weak = client.post("/api/auth/register", json={
        "username": "user_weak",
        "password": "123"
    })
    print("Registro contraseña débil (esperado 422):", res_weak.status_code)
    assert res_weak.status_code == 422, "Falló validación de contraseña corta"

    # 1.2 Registro de Usuario 1 Valido
    res_u1 = client.post("/api/auth/register", json={
        "username": "security_user1",
        "password": "Password123!"
    })
    print("Registro Usuario 1 (esperado 201):", res_u1.status_code)

    # 1.3 Registro de Usuario 2 Valido
    res_u2 = client.post("/api/auth/register", json={
        "username": "security_user2",
        "password": "Password456!"
    })
    print("Registro Usuario 2 (esperado 201):", res_u2.status_code)

    print("\n=== 2. Prueba de Cookies HttpOnly y SameSite en Login ===")
    login_u1 = client.post("/api/auth/login", json={
        "username": "security_user1",
        "password": "Password123!"
    })
    print("Login User 1 Status:", login_u1.status_code)
    token_u1 = login_u1.json().get("access_token")
    
    # Verificar presencia de Set-Cookie con HttpOnly
    cookies_header = login_u1.headers.get("set-cookie", "")
    print("Set-Cookie Header:", cookies_header)
    assert "httponly" in cookies_header.lower(), "Cookie no contiene flag HttpOnly"
    assert "samesite=lax" in cookies_header.lower(), "Cookie no contiene flag SameSite=Lax"

    login_u2 = client.post("/api/auth/login", json={
        "username": "security_user2",
        "password": "Password456!"
    })
    token_u2 = login_u2.json().get("access_token")

    print("\n=== 3. Prueba de Prevención Estricta de IDOR (Aislamiento entre Usuarios) ===")
    client.cookies.clear()
    
    # 3.1 Usuario 1 crea una transacción
    headers_u1 = {"Authorization": f"Bearer {token_u1}"}
    tx_u1 = client.post("/api/transactions", json={
        "tipo": "INCOME",
        "monto": 500000.0,
        "moneda": "ARS",
        "fecha": "2026-08-14",
        "categoria_origen_destino": "Sueldo Privado",
        "descripcion": "Registro confidencial de Usuario 1"
    }, headers=headers_u1)
    
    tx_u1_id = tx_u1.json()["id"]
    print(f"Transacción creada por Usuario 1 (ID: {tx_u1_id})")

    # 3.2 Usuario 2 intenta LEER la transacción de Usuario 1
    headers_u2 = {"Authorization": f"Bearer {token_u2}"}
    get_idor = client.get(f"/api/transactions/{tx_u1_id}", headers=headers_u2)
    print("Intento de GET cruzado de Usuario 2 (esperado 404):", get_idor.status_code)
    assert get_idor.status_code == 404, "Vulnerabilidad IDOR en lectura detectada!"

    # 3.3 Usuario 2 intenta MODIFICAR la transacción de Usuario 1
    put_idor = client.put(f"/api/transactions/{tx_u1_id}", json={
        "monto": 1.0,
        "categoria_origen_destino": "Hackeado"
    }, headers=headers_u2)
    print("Intento de PUT cruzado de Usuario 2 (esperado 404):", put_idor.status_code)
    assert put_idor.status_code == 404, "Vulnerabilidad IDOR en modificación detectada!"

    # 3.4 Usuario 2 intenta ELIMINAR la transacción de Usuario 1
    del_idor = client.delete(f"/api/transactions/{tx_u1_id}", headers=headers_u2)
    print("Intento de DELETE cruzado de Usuario 2 (esperado 404):", del_idor.status_code)
    assert del_idor.status_code == 404, "Vulnerabilidad IDOR en eliminación detectada!"

    print("\n=== AUDITORÍA FINALIZADA: 100% CONTROLES DE SEGURIDAD PASADOS EXITOSAMENTE ===")

if __name__ == "__main__":
    run_security_audit()
