import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_icons.dart';
import '../../../app/theme/app_spacing.dart';
import '../../../app/theme/app_tokens.dart';

enum NoticeTone { info, warning, error, demo }

/// Inline callout, e.g. "OCR can make mistakes" or the demo-data notice.
class NoticeBanner extends StatelessWidget {
  const NoticeBanner({
    super.key,
    required this.message,
    this.tone = NoticeTone.info,
    this.title,
  });

  final String message;
  final String? title;
  final NoticeTone tone;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final text = Theme.of(context).textTheme;
    final (icon, fg, bg) = switch (tone) {
      NoticeTone.info => (
        AppIcons.info,
        scheme.onPrimaryContainer,
        scheme.primaryContainer,
      ),
      NoticeTone.warning => (
        AppIcons.warning,
        context.tokens.due.foreground,
        context.tokens.due.background,
      ),
      NoticeTone.error => (
        AppIcons.error,
        context.tokens.missed.foreground,
        context.tokens.missed.background,
      ),
      NoticeTone.demo => (
        AppIcons.demo,
        context.tokens.upcoming.foreground,
        context.tokens.upcoming.background,
      ),
    };

    return Semantics(
      container: true,
      liveRegion: tone == NoticeTone.warning || tone == NoticeTone.error,
      child: Container(
        padding: const EdgeInsets.all(AppSpacing.sm),
        decoration: BoxDecoration(
          color: bg,
          borderRadius: BorderRadius.circular(AppRadius.control),
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, color: fg, size: 20),
            const SizedBox(width: AppSpacing.sm),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (title != null)
                    Text(title!, style: text.titleSmall?.copyWith(color: fg)),
                  Text(message, style: text.bodyMedium?.copyWith(color: fg)),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
