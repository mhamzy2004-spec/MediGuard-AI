import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';

/// "Remind me later" choices. Returns the delay, or null if dismissed.
Future<Duration?> showSnoozeSheet(BuildContext context) {
  const options = [
    (Duration(minutes: 10), 'In 10 minutes'),
    (Duration(minutes: 30), 'In 30 minutes'),
    (Duration(hours: 1), 'In 1 hour'),
  ];
  return showModalBottomSheet<Duration>(
    context: context,
    showDragHandle: true,
    constraints: const BoxConstraints(maxWidth: AppSizes.maxFormWidth),
    builder: (context) => SafeArea(
      child: Padding(
        padding: const EdgeInsets.only(bottom: AppSpacing.md),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xl),
              child: Semantics(
                header: true,
                child: Text(
                  'Remind me',
                  style: Theme.of(context).textTheme.titleLarge,
                ),
              ),
            ),
            const SizedBox(height: AppSpacing.xs),
            for (final (delay, label) in options)
              ListTile(
                minTileHeight: AppSizes.minTarget + 8,
                contentPadding: const EdgeInsets.symmetric(
                  horizontal: AppSpacing.xl,
                ),
                leading: const Icon(AppIcons.snooze),
                title: Text(label),
                onTap: () => Navigator.pop(context, delay),
              ),
          ],
        ),
      ),
    ),
  );
}
