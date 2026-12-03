import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_icons.dart';
import '../../../app/theme/app_spacing.dart';
import '../../../app/theme/app_tokens.dart';

/// Quiet "Sample data ⓘ" label for a screen header (D-042). Says honestly
/// that the screen shows sample data without competing with the content;
/// tapping explains why.
class SampleDataLabel extends StatelessWidget {
  const SampleDataLabel({super.key, required this.reason});

  /// Why this screen uses sample data, e.g. "Prescription reading isn't
  /// connected yet."
  final String reason;

  void _explain(BuildContext context) {
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      constraints: const BoxConstraints(maxWidth: AppSizes.maxFormWidth),
      builder: (context) {
        final text = Theme.of(context).textTheme;
        return SafeArea(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(
              AppSpacing.xl,
              0,
              AppSpacing.xl,
              AppSpacing.xl,
            ),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Sample data', style: text.titleLarge),
                const SizedBox(height: AppSpacing.xs),
                Text(
                  'This screen shows sample information, not your real '
                  'records. $reason',
                  style: text.bodyLarge,
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final color = context.tokens.inkMuted;
    return Semantics(
      button: true,
      label: 'Sample data. Show details',
      onTap: () => _explain(context),
      excludeSemantics: true,
      child: InkWell(
        onTap: () => _explain(context),
        borderRadius: BorderRadius.circular(AppRadius.control),
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: AppSizes.minTarget),
          child: Padding(
            padding: const EdgeInsetsDirectional.only(end: AppSpacing.xxs),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Flexible(
                  child: Text(
                    'Sample data',
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      color: color,
                      decoration: TextDecoration.underline,
                      decorationColor: color,
                    ),
                  ),
                ),
                const SizedBox(width: AppSpacing.xxs),
                Icon(AppIcons.infoOutlined, size: 16, color: color),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
