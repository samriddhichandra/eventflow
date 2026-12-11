import { useEffect, useLayoutEffect, useRef } from 'react';

/** Modal behaviour: Escape to close, body scroll lock, focus restore. */
export function useModal({ onClose, disabled = false }) {
  const closeRef = useRef(onClose);
  const disabledRef = useRef(disabled);
  useLayoutEffect(() => {
    closeRef.current = onClose;
    disabledRef.current = disabled;
  }, [onClose, disabled]);

  useEffect(() => {
    const previous = document.activeElement;
    const overflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    const onKey = (event) => {
      if (event.key === 'Escape' && !disabledRef.current) closeRef.current();
    };
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('keydown', onKey);
      document.body.style.overflow = overflow;
      if (previous instanceof HTMLElement) previous.focus();
    };
  }, []);
}
