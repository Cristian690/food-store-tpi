export const ProductoForm = () => (
  <section className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
    <h2 className="text-xl font-semibold text-slate-900">Agregar producto</h2>
    <form className="mt-4 grid gap-4 sm:grid-cols-2">
      <label className="grid gap-1 text-sm font-medium text-slate-700">
        Nombre
        <input className="rounded-md border border-slate-300 px-3 py-2 outline-none focus:border-emerald-600 focus:ring-2 focus:ring-emerald-100" type="text" placeholder="Nombre del producto" />
      </label>
      <label className="grid gap-1 text-sm font-medium text-slate-700">
        Precio
        <input className="rounded-md border border-slate-300 px-3 py-2 outline-none focus:border-emerald-600 focus:ring-2 focus:ring-emerald-100" type="number" min="0" placeholder="0" />
      </label>
      <label className="grid gap-1 text-sm font-medium text-slate-700 sm:col-span-2">
        Descripción
        <textarea className="min-h-24 rounded-md border border-slate-300 px-3 py-2 outline-none focus:border-emerald-600 focus:ring-2 focus:ring-emerald-100" placeholder="Descripción del producto" />
      </label>
      <button className="rounded-md bg-emerald-700 px-4 py-2 font-semibold text-white hover:bg-emerald-800 sm:col-span-2" type="button">
        Guardar producto
      </button>
    </form>
  </section>
)
