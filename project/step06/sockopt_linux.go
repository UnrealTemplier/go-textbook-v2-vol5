//go:build linux

package step06

import (
	"syscall"
)

const soReusePort = 15 // SO_REUSEPORT в linux/asm-generic/socket.h

// configureSocket задаёт SO_REUSEADDR и SO_REUSEPORT до bind(),
// а для клиентских сокетов Go уже включает TCP_NODELAY по умолчанию.
func configureListenSocket(fd uintptr) error {
	if err := syscall.SetsockoptInt(int(fd), syscall.SOL_SOCKET, syscall.SO_REUSEADDR, 1); err != nil {
		return err
	}
	// SO_REUSEPORT опционален на старых ядрах; игнорируем ENOPROTOOPT, если не поддерживается.
	_ = syscall.SetsockoptInt(int(fd), syscall.SOL_SOCKET, soReusePort, 1)
	return nil
}
