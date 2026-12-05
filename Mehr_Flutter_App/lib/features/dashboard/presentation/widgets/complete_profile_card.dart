import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../../../core/config/demo_mode.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/layout/app_card.dart';

import '../../../auth/presentation/providers/session_provider.dart';
import '../../../profile/presentation/providers/profile_provider.dart';
import '../../../profile/presentation/screens/edit_profile_screen.dart';

class CompleteProfileCard extends ConsumerWidget {
  const CompleteProfileCard({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final demoMode = ref.watch(demoModeProvider);
    final user = ref.watch(sessionProvider).value;

    if (demoMode || user == null) {
      return const SizedBox.shrink();
    }

    final profileState = ref.watch(profileProvider);

    return profileState.when(
      loading: () => const SizedBox.shrink(),

      error: (error, stackTrace) => const SizedBox.shrink(),

      data: (profile) {
        if (profile == null || profile.id != user.id || profile.isComplete) {
          return const SizedBox.shrink();
        }

        final text = Theme.of(context).textTheme;
        final scheme = Theme.of(context).colorScheme;

        final missingFields = <String>[
          if (profile.phoneNumber == null ||
              profile.phoneNumber!.trim().isEmpty)
            'Phone number',

          if (profile.isPatient && profile.dateOfBirth == null) 'Date of birth',

          if (profile.isPatient &&
              (profile.gender == null || profile.gender!.trim().isEmpty))
            'Gender',
        ];

        return Padding(
          padding: const EdgeInsets.only(bottom: AppSpacing.xl),
          child: AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    CircleAvatar(
                      radius: 24,
                      backgroundColor: scheme.primaryContainer,
                      child: Icon(
                        Icons.person_outline,
                        color: scheme.onPrimaryContainer,
                        size: 26,
                      ),
                    ),

                    const SizedBox(width: AppSpacing.md),

                    Expanded(
                      child: Text(
                        'Complete your profile',
                        style: text.titleMedium,
                      ),
                    ),
                  ],
                ),

                const SizedBox(height: AppSpacing.md),

                const Text(
                  'Add your missing personal information '
                  'to complete your MediGuard AI profile.',
                ),

                const SizedBox(height: AppSpacing.sm),

                Text('Missing information:', style: text.labelLarge),

                const SizedBox(height: AppSpacing.xs),

                ...missingFields.map(
                  (field) => Padding(
                    padding: const EdgeInsets.only(bottom: AppSpacing.xs),
                    child: Row(
                      children: [
                        Icon(
                          Icons.info_outline,
                          size: 18,
                          color: scheme.primary,
                        ),

                        const SizedBox(width: AppSpacing.sm),

                        Expanded(child: Text(field)),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: AppSpacing.md),

                AppButton(
                  label: 'Complete Profile',
                  icon: Icons.edit_outlined,
                  onPressed: () {
                    Navigator.of(context).push(
                      MaterialPageRoute(
                        builder: (_) => EditProfileScreen(profile: profile),
                      ),
                    );
                  },
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}
