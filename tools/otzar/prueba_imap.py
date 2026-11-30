#!/usr/bin/env python3
"""Por orden a distancia (30/11/2026): ¿la HP puede entrar a Gmail por IMAP? (en la PC vieja el filtro
Techloq lo interceptaba). Solo se conecta y mira quién firma el certificado; no usa ninguna contraseña."""
import socket
import ssl

try:
    ctx = ssl.create_default_context()
    with socket.create_connection(("imap.gmail.com", 993), timeout=20) as s:
        with ctx.wrap_socket(s, server_hostname="imap.gmail.com") as t:
            cert = t.getpeercert()
            emisor = dict(x[0] for x in cert.get("issuer", ()))
            print("IMAP OK · certificado de:", emisor.get("organizationName"), "·", emisor.get("commonName"))
            print("saludo:", t.recv(200).decode("utf-8", "replace").strip())
except Exception as e:
    print("IMAP NO:", type(e).__name__, e)
