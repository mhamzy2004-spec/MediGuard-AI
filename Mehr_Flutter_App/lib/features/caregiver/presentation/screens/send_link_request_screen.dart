import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/fields/app_text_field.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';

import '../../../auth/data/user.dart';
import '../providers/caregiver_provider.dart';

class SendLinkRequestScreen extends ConsumerStatefulWidget {
  const SendLinkRequestScreen({super.key});

  @override
  ConsumerState<SendLinkRequestScreen> createState() =>
      _SendLinkRequestScreenState();
}

class _SendLinkRequestScreenState extends ConsumerState<SendLinkRequestScreen> {
  final _formKey = GlobalKey<FormState>();

  final _emailController = TextEditingController();

  final _relationshipController = TextEditingController();

  bool _isSubmitting = false;

  @override
  void dispose() {
    _emailController.dispose();
    _relationshipController.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (_isSubmitting) return;

    if (!_formKey.currentState!.validate()) {
      return;
    }

    setState(() => _isSubmitting = true);

    try {
      await ref
          .read(caregiverActionsProvider)
          .sendRequest(
            patientEmail: _emailController.text,
            relationshipType: _relationshipController.text,
          );

      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Linking request sent successfully.')),
      );

      Navigator.of(context).pop(true);
    } catch (error) {
      if (!mounted) return;

      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(error.toString())));
    } finally {
      if (mounted) {
        setState(() => _isSubmitting = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final user = ref.watch(caregiverSessionProvider);

    if (user == null || user.role != UserRole.caregiver) {
      return const Scaffold(
        body: Center(child: Text('Caregiver access required.')),
      );
    }

    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;

    return AppScaffold(
      title: 'Link a Patient',
      maxWidth: AppSizes.maxFormWidth,

      body: Form(
        key: _formKey,

        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,

          children: [
            AppCard(
              child: Column(
                children: [
                  Icon(
                    Icons.person_add_alt_1_outlined,
                    size: 56,
                    color: scheme.primary,
                  ),

                  const SizedBox(height: AppSpacing.md),

                  Text('Connect with a Patient', style: text.titleLarge),

                  const SizedBox(height: AppSpacing.sm),

                  const Text(
                    'Send a linking request using the '
                    'patient’s registered email address.',
                    textAlign: TextAlign.center,
                  ),
                ],
              ),
            ),

            const SizedBox(height: AppSpacing.xl),

            AppTextField(
              label: 'Patient email',
              controller: _emailController,
              hint: 'patient@example.com',
              keyboardType: TextInputType.emailAddress,
              enabled: !_isSubmitting,

              validator: (value) {
                final email = value?.trim() ?? '';

                if (email.isEmpty) {
                  return 'Enter the patient email.';
                }

                if (!RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(email)) {
                  return 'Enter a valid email address.';
                }

                return null;
              },
            ),

            const SizedBox(height: AppSpacing.md),

            AppTextField(
              label: 'Relationship',
              controller: _relationshipController,
              hint: 'e.g. Parent, Sibling, Spouse',
              enabled: !_isSubmitting,

              validator: (value) {
                final relationship = value?.trim() ?? '';

                if (relationship.length < 2 || relationship.length > 50) {
                  return 'Enter a relationship of 2–50 characters.';
                }

                return null;
              },
            ),

            const SizedBox(height: AppSpacing.xl),

            AppCard(
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,

                children: [
                  Icon(Icons.privacy_tip_outlined, color: scheme.primary),

                  const SizedBox(width: AppSpacing.md),

                  const Expanded(
                    child: Text(
                      'Patient approval is required before '
                      'you can access their medication information.',
                    ),
                  ),
                ],
              ),
            ),

            const SizedBox(height: AppSpacing.xl),

            AppButton(
              label: 'Send Request',
              icon: Icons.send_outlined,
              isLoading: _isSubmitting,
              onPressed: _isSubmitting ? null : _submit,
            ),

            const SizedBox(height: AppSpacing.md),

            AppButton(
              label: 'Cancel',
              variant: AppButtonVariant.secondary,
              onPressed: _isSubmitting
                  ? null
                  : () => Navigator.of(context).pop(),
            ),
          ],
        ),
      ),
    );
  }
}
