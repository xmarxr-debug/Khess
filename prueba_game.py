from game import Game

juego = Game()

print("1. Crear partida:")
print("Pieza inicial:", juego.get_piece(6, 4))
print("Turno inicial:", juego.get_turn())

print("\n2. Movimientos legales:")
movimientos = juego.get_legal_moves((6, 4))
print(movimientos)

print("\n3. Realizar movimiento:")
resultado = juego.make_move((6, 4), (4, 4))
print("Movimiento realizado:", resultado)
print("Pieza en destino:", juego.get_piece(4, 4))
print("Nuevo turno:", juego.get_turn())

print("\n4. Historial:")
print(juego.get_history())

print("\n5. Deshacer movimiento:")
resultado = juego.undo()
print("Resultado:", resultado)
print("Pieza en origen:", juego.get_piece(6, 4))
print("Turno después de deshacer:", juego.get_turn())

print("\n6. Reiniciar partida:")
juego.reset()
print("Pieza inicial:", juego.get_piece(6, 4))
print("Turno:", juego.get_turn())

print("\n7. Estado de la partida:")
print(juego.get_status())
