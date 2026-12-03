import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_spacing.dart';
import '../buttons/app_button.dart';

/// Asks before an action the user may regret. Returns true only when the
/// confirm button is pressed; dismissing counts as cancel.
Future<bool> showConfirmSheet(
  BuildContext context, {
  required String title,
  required String message,
  required String confirmLabel,
  required String cancelLabel,
}) async {
  final result = await showModalBottomSheet<bool>(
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
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Semantics(
                header: true,
                child: Text(title, style: text.titleLarge),
              ),
              const SizedBox(height: AppSpacing.xs),
              Text(message, style: text.bodyLarge),
              const SizedBox(height: AppSpacing.xl),
              AppButton(
                label: confirmLabel,
                onPressed: () => Navigator.pop(context, true),
              ),
              const SizedBox(height: AppSpacing.sm),
              AppButton(
                label: cancelLabel,
                variant: AppButtonVariant.secondary,
                onPressed: () => Navigator.pop(context, false),
              ),
            ],
          ),
        ),
      );
    },
  );
  return result ?? false;
}
