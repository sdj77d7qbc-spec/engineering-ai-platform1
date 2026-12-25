export default function Engineering() {
  return (
    <section>
      <h1>Engineering</h1>
      <p>Run design calculations against the engineering library.</p>
      <ul>
        <li>Concrete beam flexure (ACI 318)</li>
        <li>Steel tension member (AISC 360)</li>
        <li>Shallow foundation bearing capacity (Terzaghi)</li>
        <li>Retaining-wall stability</li>
      </ul>
      <p><em>Forms wired to <code>/api/structural/*</code> — TODO.</em></p>
    </section>
  );
}
