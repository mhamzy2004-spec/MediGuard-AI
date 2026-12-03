import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../data/user.dart';

/// Patient or caregiver choice. Only these two roles can self-register
/// (backend app/schemas/auth.py).
class RolePicker extends StatelessWidget {
  const RolePicker({super.key, required this.value, required this.onChanged});

  final UserRole value;
  final ValueChanged<UserRole> onChanged;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text('I am a', style: Theme.of(context).textTheme.titleSmall),
        const SizedBox(height: AppSpacing.xs),
        SegmentedButton<UserRole>(
          showSelectedIcon: false,
          style: const ButtonStyle(
            minimumSize: WidgetStatePropertyAll(
              Size(0, AppSizes.controlHeight),
            ),
          ),
          segments: const [
            ButtonSegment(
              value: UserRole.patient,
              icon: Icon(AppIcons.patient),
              label: Text('Patient'),
            ),
            ButtonSegment(
              value: UserRole.caregiver,
              icon: Icon(AppIcons.caregiver),
              label: Text('Caregiver'),
            ),
          ],
          selected: {value},
          onSelectionChanged: (selection) => onChanged(selection.single),
        ),
      ],
    );
  }
}
