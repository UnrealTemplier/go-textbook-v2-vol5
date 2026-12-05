//go:build !linux

package final

func configureListenSocket(fd uintptr) error {
	return nil
}
