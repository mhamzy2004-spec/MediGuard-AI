import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';

class MedicineScanTips extends StatelessWidget {
  const MedicineScanTips({super.key});

  static const _tips = [
    (Icons.light_mode_outlined, 'Use good lighting and avoid reflections.'),
    (Icons.medication_outlined, 'Capture the front of one medicine box.'),
    (Icons.center_focus_strong, 'Keep the medicine name and strength visible.'),
    (Icons.zoom_in, 'Make sure all packaging text is readable.'),
    (
      Icons.info_outline,
      'Loose pills and handwritten prescriptions are not supported by this scanner.',
    ),
  ];

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('Tips for accurate recognition', style: text.titleMedium),
        const SizedBox(height: AppSpacing.sm),
        for (final (icon, tip) in _tips)
          Padding(
            padding: const EdgeInsets.only(bottom: AppSpacing.xs),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(icon, size: 20, color: text.bodyMedium?.color),
                const SizedBox(width: AppSpacing.xs),
                Expanded(child: Text(tip, style: text.bodyMedium)),
              ],
            ),
          ),
      ],
    );
  }
}
