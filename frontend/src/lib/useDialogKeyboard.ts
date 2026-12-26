"use client";

import { useEffect, useRef } from "react";

const openDialogs: HTMLDivElement[] = [];
const focusableSelector = "a[href], button, input, select, textarea, [tabindex]";

export function useDialogKeyboard(open: boolean, onClose: () => void) {
  const dialogRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!open || !dialog) return;

    const trigger = document.activeElement;
    openDialogs.push(dialog);
    dialog.focus({ preventScroll: true });

    const handleKeyDown = (event: KeyboardEvent) => {
      if (openDialogs[openDialogs.length - 1] !== dialog || event.defaultPrevented) return;

      if (event.key === "Escape") {
        event.preventDefault();
        event.stopPropagation();
        if (!event.repeat) onClose();
        return;
      }

      if (event.key !== "Tab") return;

      const focusable = Array.from(dialog.querySelectorAll<HTMLElement>(focusableSelector))
        .filter((element) => element.tabIndex >= 0
          && !element.matches(":disabled")
          && element.getClientRects().length > 0
          && getComputedStyle(element).visibility === "visible");
      const currentIndex = focusable.findIndex((element) => element === document.activeElement);
      const next = event.shiftKey
        ? focusable[currentIndex > 0 ? currentIndex - 1 : focusable.length - 1]
        : focusable[currentIndex + 1] ?? focusable[0];

      event.preventDefault();
      (next ?? dialog).focus();
    };

    document.addEventListener("keydown", handleKeyDown, true);
    return () => {
      document.removeEventListener("keydown", handleKeyDown, true);
      const isTop = openDialogs[openDialogs.length - 1] === dialog;
      openDialogs.splice(openDialogs.indexOf(dialog), 1);
      if (!isTop) return;

      const parent = openDialogs[openDialogs.length - 1];
      if (trigger instanceof HTMLElement && trigger.isConnected && (!parent || parent.contains(trigger))) {
        trigger.focus({ preventScroll: true });
      } else {
        parent?.focus({ preventScroll: true });
      }
    };
  }, [open, onClose]);

  return dialogRef;
}
