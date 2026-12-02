/* Copia para vídeo: la web se abre desde disco (file://), donde fetch() a ficheros locales no funciona.
   Este fichero sustituye fetch() para los ficheros de la propia copia: cada dato está en «<fichero>.js»,
   que llama a __dato(ruta, contenido), y se carga con una etiqueta <script>. Las direcciones externas
   (calles del IGN, buscador de CartoCiudad) siguen yendo por la red.
   Lo genera herramientas/empaquetar_video.py; no se usa en la web publicada. */
(function () {
  const nativo = window.fetch ? window.fetch.bind(window) : null;
  const datos = {}, pendientes = {};
  window.__dato = (ruta, valor) => { datos[ruta] = valor; };
  const buscar = (camino) => { for (const k in datos) if (camino.endsWith("/" + k)) return datos[k]; };
  const respuesta = (v) => v === undefined
    ? { ok: false, status: 404, json: () => Promise.reject(new Error("404")), text: () => Promise.resolve("") }
    : { ok: true, status: 200,
        json: () => Promise.resolve(typeof v === "string" ? JSON.parse(v) : structuredClone(v)),
        text: () => Promise.resolve(typeof v === "string" ? v : JSON.stringify(v)) };
  window.fetch = function (url, opciones) {
    const u = new URL(typeof url === "string" ? url : url.url, document.baseURI);
    if (u.protocol !== location.protocol || u.host !== location.host) return nativo(url, opciones);
    const camino = decodeURIComponent(u.pathname);
    if (!pendientes[camino]) pendientes[camino] = new Promise((ok) => {
      if (buscar(camino) !== undefined) return ok();
      const s = document.createElement("script");
      s.src = u.origin === "null" ? "file://" + u.pathname + ".js" : u.origin + u.pathname + ".js";
      s.onload = s.onerror = () => ok();
      document.head.appendChild(s);
    });
    return pendientes[camino].then(() => respuesta(buscar(camino)));
  };

  /* Ayudas para el guion de gestos. Los desplegables nativos (<select>) no se pueden pulsar desde el
     capturador: VIDEO.elegir("#eleccion", "2019b") cambia el valor y avisa a la página, como si se eligiera a mano.
     El valor puede ser el `value` de la opción o su texto visible. */
  window.VIDEO = {
    elegir(selector, valor) {
      const s = document.querySelector(selector);
      if (!s) return false;
      const op = [...s.options].find((o) => o.value === String(valor) || o.textContent.trim() === String(valor));
      if (!op) return false;
      s.value = op.value;
      s.dispatchEvent(new Event("input", { bubbles: true }));
      s.dispatchEvent(new Event("change", { bubbles: true }));
      return true;
    },
    opciones(selector) { const s = document.querySelector(selector); return s ? [...s.options].map((o) => [o.value, o.textContent.trim()]) : []; },
  };
})();
