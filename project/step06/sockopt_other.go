//go:build !linux

package step06

func configureListenSocket(fd uintptr) error {
	return nil
}
