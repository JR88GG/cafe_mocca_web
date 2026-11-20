// js/adapters.js
function mapaDeCategorias(categorias) {
    const mapa = {};
    (categorias || []).forEach((c) => {
        mapa[c.id] = c.nombre;
    });
    return mapa;
}

function adaptarProducto(producto, mapaCategorias) {
    const disponibilidad = producto.disponibilidad || 'inmediata';
    return {
        id: producto.id,
        nombre: producto.nombre,
        categoria: producto.categoria || mapaCategorias[producto.categoria_id] || 'General',
        categoria_id: producto.categoria_id,
        descripcion: producto.descripcion || '',
        precio_base: Number.parseFloat(producto.precio_base) || 0,
        imagen_url: producto.imagen_url || 'img/productos/latte-especial.webp',
        activo: producto.activo !== false,
        es_personalizable: !!producto.es_personalizable,
        disponible_hoy: disponibilidad === 'inmediata',
        disponibilidad: disponibilidad,
        horas_anticipacion: producto.horas_anticipacion || 0,
        alergenos: producto.alergenos || ''
    };
}