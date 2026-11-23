package users

// Valor returns the link target. Added for the native R4 projection of the thesis
// (the embedded string of Href is unexported outside this package).
func (h Href) Valor() string {
	return h.string
}
