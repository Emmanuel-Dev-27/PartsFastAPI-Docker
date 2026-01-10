export default function Statistics() {
  return (
    <div className="grid">
      <article>
        <header>Ingresos Totales</header>
        <h3>$45,231.89</h3>
        <footer>+20.1% respecto al mes pasado</footer>
      </article>
      <article>
        <header>Órdenes Activas</header>
        <h3>23</h3>
        <footer>5 pendientes de envío</footer>
      </article>
      <article>
        <header>Stock Bajo</header>
        <h3>12</h3>
        <footer>Artículos requieren validación</footer>
      </article>
      <article>
        <header>Nuevos Clientes</header>
        <h3>+48</h3>
        <footer>Esta semana</footer>
      </article>
    </div>
  );
}
