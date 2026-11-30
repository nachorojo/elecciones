/* Páginas de uso interno: sin la llave, se va a ondacero.es. La llave se pasa UNA vez en la dirección (?llave=…) y el
   navegador la recuerda. Aquí solo está su huella, no la llave. Es discreción, no seguridad: los ficheros de datos y los
   módulos de /embed/ y /directo/ (OBS) siguen siendo accesibles por su dirección. Se carga en el <head> de cada página
   interna: <script src="puerta.js"></script> (o "../puerta.js"). */
(function () {
  const CLAVE = "oc29n_llave", HUELLA = "efe32267";
  const huella = (s) => { let h = 2166136261; for (const c of s) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619) >>> 0; } return h.toString(16); };
  const q = new URLSearchParams(location.search);
  if (q.has("limpio")) return;                    // piezas de redes como fuente de OBS: sin menú ni controles
  const dada = q.get("llave");
  let vale = !!dada && huella(dada) === HUELLA;
  try {
    if (vale) localStorage.setItem(CLAVE, dada);
    vale = vale || huella(localStorage.getItem(CLAVE) || "") === HUELLA;
  } catch (e) { /* sin almacenamiento (ventana privada estricta): vale solo con la llave en la dirección */ }
  if (vale) {
    if (dada) { q.delete("llave"); const resto = q.toString().replace(/=(&|$)/g, "$1"); history.replaceState(null, "", location.pathname + (resto ? "?" + resto : "") + location.hash); }
    return;
  }
  document.documentElement.style.display = "none";
  location.replace("https://www.ondacero.es/");
})();
