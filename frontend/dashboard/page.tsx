import { StatCard } from "@/components/StatCard";

export default function Dashboard() {
  return (
    <section>
      <h1>Dashboard</h1>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: "1rem" }}>
        <StatCard label="Active projects" value="—" />
        <StatCard label="Calculations run" value="—" />
        <StatCard label="Reports generated" value="—" />
      </div>
    </section>
  );
}
