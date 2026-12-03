import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';

/// Short guidance for a readable photo.
class ScanTips extends StatelessWidget {
  const ScanTips({super.key});

  static const _tips = [
    (AppIcons.afternoon, 'Use good light and avoid shadows.'),
    (AppIcons.prescription, 'Lay the paper flat and fill the frame.'),
    (AppIcons.zoom, 'Check that every word is sharp and readable.'),
  ];

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        for (final (icon, tip) in _tips)
          Padding(
            padding: const EdgeInsets.only(bottom: AppSpacing.xs),
            child: Row(
              children: [
                Icon(icon, size: 18, color: text.bodyMedium?.color),
                const SizedBox(width: AppSpacing.xs),
                Expanded(child: Text(tip, style: text.bodyMedium)),
              ],
            ),
          ),
      ],
    );
  }
}
