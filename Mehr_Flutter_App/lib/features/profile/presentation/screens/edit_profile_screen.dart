import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/fields/app_text_field.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';

import '../../data/profile.dart';
import '../providers/profile_provider.dart';

class EditProfileScreen extends ConsumerStatefulWidget {
  const EditProfileScreen({super.key, required this.profile});

  final Profile profile;

  @override
  ConsumerState<EditProfileScreen> createState() => _EditProfileScreenState();
}

class _EditProfileScreenState extends ConsumerState<EditProfileScreen> {
  final _formKey = GlobalKey<FormState>();

  late final TextEditingController _nameController;
  late final TextEditingController _phoneController;

  DateTime? _dateOfBirth;
  String? _gender;

  bool _isSaving = false;

  static const _genders = {
    'male': 'Male',
    'female': 'Female',
    'other': 'Other',
    'prefer not to say': 'Prefer not to say',
  };

  @override
  void initState() {
    super.initState();

    _nameController = TextEditingController(text: widget.profile.fullName);

    _phoneController = TextEditingController(
      text: widget.profile.phoneNumber ?? '',
    );

    _dateOfBirth = widget.profile.dateOfBirth;

    _gender = _genders.containsKey(widget.profile.gender)
        ? widget.profile.gender
        : null;
  }

  @override
  void dispose() {
    _nameController.dispose();
    _phoneController.dispose();

    super.dispose();
  }

  String _formatDate(DateTime date) {
    return '${date.day.toString().padLeft(2, '0')}/'
        '${date.month.toString().padLeft(2, '0')}/'
        '${date.year}';
  }

  String _apiDate(DateTime date) {
    return '${date.year}-'
        '${date.month.toString().padLeft(2, '0')}-'
        '${date.day.toString().padLeft(2, '0')}';
  }

  Future<void> _selectDate() async {
    final today = DateTime.now();

    final selected = await showDatePicker(
      context: context,
      initialDate: _dateOfBirth ?? DateTime(2000, 1, 1),
      firstDate: DateTime(1900),
      lastDate: today,
    );

    if (!mounted || selected == null) return;

    setState(() {
      _dateOfBirth = selected;
    });
  }

  String? _validateName(String? value) {
    final name = value?.trim() ?? '';

    if (name.length < 2) {
      return 'Please enter your full name.';
    }

    if (name.length > 150) {
      return 'Name must not exceed 150 characters.';
    }

    return null;
  }

  String? _validatePhone(String? value) {
    final phone = value?.trim() ?? '';

    if (phone.isEmpty) return null;

    if (phone.length > 30 || !RegExp(r'^[0-9+() -]+$').hasMatch(phone)) {
      return 'Please enter a valid phone number.';
    }

    final digits = phone.replaceAll(RegExp(r'\D'), '');

    if (digits.length < 7 || digits.length > 15) {
      return 'Phone number must contain 7 to 15 digits.';
    }

    return null;
  }

  Future<void> _saveProfile() async {
    if (_isSaving) return;

    if (!_formKey.currentState!.validate()) {
      return;
    }

    setState(() {
      _isSaving = true;
    });

    final phone = _phoneController.text.trim();

    final updates = <String, dynamic>{
      'full_name': _nameController.text.trim(),
      'phone_number': phone.isEmpty ? null : phone,
    };

    // Only patients can update these fields.
    if (widget.profile.isPatient) {
      updates['date_of_birth'] = _dateOfBirth == null
          ? null
          : _apiDate(_dateOfBirth!);

      updates['gender'] = _gender;
    }

    try {
      await ref.read(profileProvider.notifier).updateProfile(updates);

      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Profile updated successfully.'),
          backgroundColor: Colors.green,
        ),
      );

      Navigator.of(context).pop(true);
    } on ApiException catch (error) {
      if (!mounted) return;

      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(error.message)));
    } catch (_) {
      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Unable to update profile. Please try again.'),
        ),
      );
    } finally {
      if (mounted) {
        setState(() {
          _isSaving = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return AppScaffold(
      title: 'Edit Profile',
      maxWidth: AppSizes.maxFormWidth,
      body: Form(
        key: _formKey,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            AppCard(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(
                    'Personal Information',
                    style: Theme.of(context).textTheme.titleLarge,
                  ),

                  const SizedBox(height: AppSpacing.md),

                  AppTextField(
                    label: 'Full name',
                    controller: _nameController,
                    validator: _validateName,
                    enabled: !_isSaving,
                  ),

                  const SizedBox(height: AppSpacing.md),

                  InputDecorator(
                    decoration: const InputDecoration(
                      labelText: 'Email address',
                    ),
                    child: Text(widget.profile.email),
                  ),

                  const SizedBox(height: AppSpacing.xs),

                  const Text('Email address cannot be changed here.'),

                  const SizedBox(height: AppSpacing.md),

                  AppTextField(
                    label: 'Phone number',
                    controller: _phoneController,
                    keyboardType: TextInputType.phone,
                    hint: '03XXXXXXXXX',
                    validator: _validatePhone,
                    enabled: !_isSaving,
                  ),

                  // Patient-specific fields.
                  if (widget.profile.isPatient) ...[
                    const SizedBox(height: AppSpacing.md),

                    OutlinedButton.icon(
                      onPressed: _isSaving ? null : _selectDate,
                      icon: const Icon(Icons.calendar_today_outlined),
                      label: Text(
                        _dateOfBirth == null
                            ? 'Select date of birth'
                            : _formatDate(_dateOfBirth!),
                      ),
                    ),

                    const SizedBox(height: AppSpacing.md),

                    InputDecorator(
                      decoration: const InputDecoration(labelText: 'Gender'),
                      child: DropdownButtonHideUnderline(
                        child: DropdownButton<String>(
                          value: _gender,
                          isExpanded: true,
                          hint: const Text('Select gender'),
                          items: _genders.entries.map((entry) {
                            return DropdownMenuItem<String>(
                              value: entry.key,
                              child: Text(entry.value),
                            );
                          }).toList(),
                          onChanged: _isSaving
                              ? null
                              : (value) {
                                  setState(() {
                                    _gender = value;
                                  });
                                },
                        ),
                      ),
                    ),
                  ],
                ],
              ),
            ),

            const SizedBox(height: AppSpacing.xl),

            AppButton(
              label: 'Save Changes',
              isLoading: _isSaving,
              onPressed: _isSaving ? null : _saveProfile,
            ),

            const SizedBox(height: AppSpacing.sm),

            AppButton(
              label: 'Cancel',
              variant: AppButtonVariant.secondary,
              onPressed: _isSaving ? null : () => Navigator.of(context).pop(),
            ),
          ],
        ),
      ),
    );
  }
}
