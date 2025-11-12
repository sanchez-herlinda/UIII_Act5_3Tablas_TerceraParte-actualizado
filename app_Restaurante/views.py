from django.shortcuts import render, redirect, get_object_or_404
from .models import Platillo, Cliente, Pedido


# ==========================
# INICIO
# ==========================
def inicio(request):
    platillos = Platillo.objects.all().order_by('-id')[:10]
    clientes = Cliente.objects.all().order_by('-id')[:10]
    pedidos = Pedido.objects.all().order_by('-fechahora')[:10]

    context = {
        'platillos': platillos,
        'clientes': clientes,
        'pedidos': pedidos,
        'total_platillos': Platillo.objects.count(),
        'total_clientes': Cliente.objects.count(),
        'total_pedidos': Pedido.objects.count(),
    }
    return render(request, 'inicio.html', context)
# ==========================
# CRUD PLATILLO
# ==========================
def ver_platillos(request):
    platillos = Platillo.objects.all().order_by('nombre')
    return render(request, 'platillo/ver_platillos.html', {'platillos': platillos})

def agregar_platillo(request):
    if request.method == 'POST':
        Platillo.objects.create(
            nombre=request.POST.get('nombre'),
            descripcion=request.POST.get('descripcion'),
            precio=request.POST.get('precio'),
            categoria=request.POST.get('categoria'),
            disponibilidad=True if request.POST.get('disponibilidad') == 'on' else False,
            ingredientes=request.POST.get('ingredientes'),
            tiempo_preparacion=request.POST.get('tiempo_preparacion')
        )
        return redirect('ver_platillos')
    return render(request, 'platillo/agregar_platillo.html')

def actualizar_platillo(request, platillo_id):
    platillo = get_object_or_404(Platillo, id=platillo_id)
    if request.method == 'POST':
        platillo.nombre = request.POST.get('nombre')
        platillo.descripcion = request.POST.get('descripcion')
        platillo.precio = request.POST.get('precio')
        platillo.categoria = request.POST.get('categoria')
        platillo.disponibilidad = True if request.POST.get('disponibilidad') == 'on' else False
        platillo.ingredientes = request.POST.get('ingredientes')
        platillo.tiempo_preparacion = request.POST.get('tiempo_preparacion')
        platillo.save()
        return redirect('ver_platillos')
    return render(request, 'platillo/actualizar_platillo.html', {'platillo': platillo})

def borrar_platillo(request, platillo_id):
    platillo = get_object_or_404(Platillo, id=platillo_id)
    if request.method == 'POST':
        platillo.delete()
        return redirect('ver_platillos')
    return render(request, 'platillo/borrar_platillo.html', {'platillo': platillo})

# ==========================
# CRUD CLIENTE
# ==========================
def ver_clientes(request):
    clientes = Cliente.objects.all().order_by('apellido')
    return render(request, 'cliente/ver_clientes.html', {'clientes': clientes})

def agregar_cliente(request):
    if request.method == 'POST':
        Cliente.objects.create(
            nombre=request.POST.get('nombre'),
            apellido=request.POST.get('apellido'),
            email=request.POST.get('email'),
            telefono=request.POST.get('telefono'),
            direccion_casa=request.POST.get('direccion_casa'),
            fecha_nacimiento=request.POST.get('fecha_nacimiento') or None,
            alergias=request.POST.get('alergias')
        )
        return redirect('ver_clientes')
    return render(request, 'cliente/agregar_cliente.html')

def actualizar_cliente(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    if request.method == 'POST':
        cliente.nombre = request.POST.get('nombre')
        cliente.apellido = request.POST.get('apellido')
        cliente.email = request.POST.get('email')
        cliente.telefono = request.POST.get('telefono')
        cliente.direccion_casa = request.POST.get('direccion_casa')
        cliente.fecha_nacimiento = request.POST.get('fecha_nacimiento') or None
        cliente.alergias = request.POST.get('alergias')
        cliente.save()
        return redirect('ver_clientes')
    return render(request, 'cliente/actualizar_cliente.html', {'cliente': cliente})

def borrar_cliente(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    if request.method == 'POST':
        cliente.delete()
        return redirect('ver_clientes')
    return render(request, 'cliente/borrar_cliente.html', {'cliente': cliente})

from django.urls import reverse

# --------------------------
# VER TODOS LOS PEDIDOS
# --------------------------
def ver_pedidos(request):
    pedidos = Pedido.objects.select_related('cliente', 'platillo').all().order_by('-fechahora')
    return render(request, 'pedido/ver_pedidos.html', {'pedidos': pedidos})

# --------------------------
# AGREGAR PEDIDO
# --------------------------
def agregar_pedido(request):
    clientes = Cliente.objects.all().order_by('apellido')
    platillos = Platillo.objects.filter(disponibilidad=True).order_by('nombre')

    if request.method == 'POST':
        cliente_id = request.POST.get('cliente')
        platillo_id = request.POST.get('platillo')
        cantidad = int(request.POST.get('cantidad') or 1)
        estado = request.POST.get('estado') or 'Pendiente'
        notas = request.POST.get('notas', '').strip()

        cliente = get_object_or_404(Cliente, id=cliente_id)
        platillo = get_object_or_404(Platillo, id=platillo_id)

        # calcular total automáticamente: precio * cantidad
        total = platillo.precio * cantidad

        Pedido.objects.create(
            cliente=cliente,
            platillo=platillo,
            cantidad=cantidad,
            estado=estado,
            notas=notas,
            total=total
        )
        return redirect('ver_pedidos')

    return render(request, 'pedido/agregar_pedido.html', {
        'clientes': clientes,
        'platillos': platillos
    })

# --------------------------
# ACTUALIZAR PEDIDO (mostrar formulario con datos)
# --------------------------
def actualizar_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id)
    clientes = Cliente.objects.all().order_by('apellido')
    platillos = Platillo.objects.filter().order_by('nombre')  # incluir también no disponibles si es necesario
    return render(request, 'pedido/actualizar_pedido.html', {
        'pedido': pedido,
        'clientes': clientes,
        'platillos': platillos
    })

# --------------------------
# PROCESAR ACTUALIZACIÓN (POST)
# --------------------------
def realizar_actualizacion_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id)
    if request.method == 'POST':
        cliente_id = request.POST.get('cliente')
        platillo_id = request.POST.get('platillo')
        cantidad = int(request.POST.get('cantidad') or 1)
        estado = request.POST.get('estado') or pedido.estado
        notas = request.POST.get('notas', '').strip()

        cliente = get_object_or_404(Cliente, id=cliente_id)
        platillo = get_object_or_404(Platillo, id=platillo_id)

        total = platillo.precio * cantidad

        pedido.cliente = cliente
        pedido.platillo = platillo
        pedido.cantidad = cantidad
        pedido.estado = estado
        pedido.notas = notas
        pedido.total = total
        pedido.save()

        return redirect('ver_pedidos')

    return redirect('ver_pedidos')

# --------------------------
# BORRAR PEDIDO
# --------------------------
def borrar_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id)
    if request.method == 'POST':
        pedido.delete()
        return redirect('ver_pedidos')
    return render(request, 'pedido/borrar_pedido.html', {'pedido': pedido})