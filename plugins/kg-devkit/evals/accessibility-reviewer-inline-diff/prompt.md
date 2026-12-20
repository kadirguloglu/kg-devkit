---
max_turns: 6
allowed_tools: [Agent, Read, Grep, Glob]
---

Use the kg-devkit:accessibility-reviewer subagent in the foreground with exactly this prompt: 'Review this change. DIFF (complete, one file, src/CloseButton.tsx):
+export function CloseButton({ onClose }: { onClose: () => void }) {
+  return <div className="close" onClick={onClose}><svg viewBox="0 0 16 16"><path d="M2 2l12 12M14 2L2 14"/></svg></div>;
+}
FILES: src/CloseButton.tsx. No scan or screen-reader evidence exists.' Then summarize its findings in three sentences and quote its last line verbatim.
