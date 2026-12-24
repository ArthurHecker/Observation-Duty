class_name Toque
extends Button
## Botão com alvo de toque de 130 px mesmo quando o desenho é menor: a sobra fica invisível em volta dele.

const ALVO := 130.0


static func area(tam: Vector2) -> Rect2:
	var s := Vector2(maxf(0.0, ALVO - tam.x), maxf(0.0, ALVO - tam.y)) / 2
	return Rect2(-s, tam + s * 2)


func _has_point(p: Vector2) -> bool:
	return area(size).has_point(p)
