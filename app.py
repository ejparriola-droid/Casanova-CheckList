
                actual = mapa[elegido]

                with st.form(
                    f"editar_requisito_{elegido}"
                ):

                    activo = st.checkbox(
                        "Requisito activo",
                        value=bool(actual["activo"])
                    )

                    orden = st.number_input(
                        "Orden",
                        min_value=1,
                        value=int(actual["orden"])
                    )

                    guardar = st.form_submit_button(
                        "Guardar cambios"
                    )

                if guardar:

                    db.table(
                        "checklist_requisitos"
                    ).update({
                        "activo": activo,
                        "orden": int(orden)
                    }).eq(
                        "id", elegido
                    ).execute()

                    st.rerun()

            st.markdown("### Agregar requisito")

            with st.form("nuevo_requisito"):

                categoria = st.text_input("Categoría")
                requisito = st.text_input("Requisito")
                requiere_fecha = st.checkbox(
                    "Solicitar fecha"
                )
                nombre_fecha = st.text_input(
                    "Nombre del campo de fecha"
                )

                orden = st.number_input(
                    "Orden del nuevo requisito",
                    min_value=1,
                    value=8
                )

                agregar = st.form_submit_button(
                    "Agregar requisito"
                )

            if agregar:

                if not categoria.strip() or not requisito.strip():
                    st.warning(
                        "Completa la categoría y el requisito."
                    )

                elif requiere_fecha and not nombre_fecha.strip():
                    st.warning("Indica el nombre de la fecha.")

                elif any(
                    normalizar_texto(r["requisito"])
                    == normalizar_texto(requisito)
                    for r in requisitos
                ):
                    st.warning("El requisito ya existe.")

                else:

                    db.table(
                        "checklist_requisitos"
                    ).insert({
                        "categoria": categoria.upper(),
                        "requisito": requisito.upper(),
                        "requiere_fecha": requiere_fecha,
                        "nombre_campo_fecha": (
                            nombre_fecha.upper()
                            if requiere_fecha else None
                        ),
                        "activo": True,
                        "orden": int(orden)
                    }).execute()

                    st.rerun()

        except Exception:
            st.error(
                "No fue posible administrar los requisitos."
            )


elif modulo == "Mi contraseña":
    st.subheader("Cambiar mi contraseña")
    with st.form("cambiar_clave"):
        anterior = st.text_input("Contraseña actual", type="password")
        nueva = st.text_input("Nueva contraseña (mínimo 8 caracteres)", type="password")
        confirmar = st.text_input("Confirmar nueva contraseña", type="password")
        cambiar = st.form_submit_button("Cambiar contraseña")
    if cambiar:
        if len(nueva) < 8 or nueva != confirmar:
            st.warning("La contraseña debe tener al menos 8 caracteres y coincidir con la confirmación.")
        else:
            try:
                correo = db.auth.get_user().user.email
                db.auth.sign_in_with_password({"email": correo, "password": anterior})
                db.auth.update_user({"password": nueva})
                st.success("Contraseña actualizada.")
            except Exception:
                st.error("No se pudo cambiar la contraseña. Verifica la contraseña actual.")
