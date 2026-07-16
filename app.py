import sys

class HealthRecord:
    def __init__(self, record_id, pet_id, details, record_date):
        self.record_id = record_id
        self.pet_id = pet_id
        self.details = details
        self.record_date = record_date

class Pet:
    def __init__(self, pet_id, name, species):
        self.pet_id = pet_id
        self.name = name
        self.species = species
        self.status = 'Available'  # Initial status
        self.health_records = []

    def add_health_record(self, record_id, details, record_date):
        record = HealthRecord(record_id, self.pet_id, details, record_date)
        self.health_records.append(record)

    def update_status(self, new_status):
        if new_status in ['Available', 'Pending', 'Approved', 'Adopted']:
            self.status = new_status


class AdoptionApplication:
    def __init__(self, application_id, user_id, pet_id, applicant_name, pet_name):
        self.application_id = application_id
        self.user_id = user_id
        self.pet_id = pet_id
        self.applicant_name = applicant_name
        self.pet_name = pet_name
        self.status = 'Pending'  # Initial application status


class PetAdoptionSystem:
    def __init__(self):
        self.pets = {}
        self.applications = {}
        self.pet_counter = 0
        self.app_counter = 0
        self.seed_initial_data()

    def seed_initial_data(self):
        # Seeding data to match the provided console output snippet
        initial_pets = [
            ("Buddy", "Dog"), ("Whiskers", "Cat"), ("Rocky", "Dog"), 
            ("Luna", "Cat"), ("Max", "Dog"), ("Smokey", "Cat"), 
            ("Daisy", "Dog"), ("Oliver", "Cat"), ("Thumper", "Rabbit"), 
            ("Sheldon", "Tortoise")
        ]
        for name, species in initial_pets:
            self.add_pet(name, species)
            
        # Add a sample health record to Rocky for completeness
        self.pets[3].add_health_record(1, "Fully Vaccinated, Dewormed", "01-09-2025")

    def add_pet(self, name, species):
        self.pet_counter += 1
        new_pet = Pet(self.pet_counter, name, species)
        self.pets[self.pet_counter] = new_pet
        return new_pet

    def list_available_pets(self):
        available_pets = [p for p in self.pets.values() if p.status in ['Available', 'Pending', 'Approved']]
        if not available_pets:
            print("\nNo pets available for adoption at the moment.")
            return
        print("\n--- Pets Available for Adoption ---")
        for pet in available_pets:
            print(f"ID: {pet.pet_id}, Name: {pet.name}, Species: {pet.species} (Status: {pet.status})")

    def view_pet_details(self, pet_id):
        pet = self.pets.get(pet_id)
        if not pet:
            print("\n[Error] Pet not found.")
            return
        print(f"\n===== Pet Details for {pet.name} =====")
        print(f"ID: {pet.pet_id}")
        print(f"Name: {pet.name}")
        print(f"Species: {pet.species}")
        print(f"Current Status: {pet.status}")
        print("Health Records:")
        if not pet.health_records:
            print("  No health records available.")
        for record in pet.health_records:
            print(f"  [{record.record_date}] ID: {record.record_id} - {record.details}")

    def submit_application(self, user_name, pet_id):
        pet = self.pets.get(pet_id)
        if not pet:
            print("\n[Error] Pet not found.")
            return
        if pet.status != 'Available':
            print(f"\n[Error] {pet.name} is not available for application (Status: {pet.status}).")
            return

        self.app_counter += 1
        # Simple deterministic hash string for user identification based on name
        user_id = str(abs(hash(user_name)))[:6] 
        
        new_app = AdoptionApplication(self.app_counter, user_id, pet_id, user_name, pet.name)
        self.applications[self.app_counter] = new_app
        pet.update_status('Pending')
        print(f"\nApplication submitted successfully! Application ID: {self.app_counter}")

    def view_user_dashboard(self, user_name):
        print(f"\n--- {user_name}'s Adoption Dashboard ---")
        user_apps = [app for app in self.applications.values() if app.applicant_name.lower() == user_name.lower()]
        
        if not user_apps:
            print("Your Applications: None")
            return
            
        print("Your Applications:")
        for app in user_apps:
            print(f"  App ID: {app.application_id} for {app.pet_name} (Pet ID: {app.pet_id}), Status: {app.status}")
        
        # Check if user has an approved option to finalize
        approved_apps = [app for app in user_apps if app.status == 'Approved']
        if approved_apps:
            print("\n🌟 You have an approved application! You can now finalize your adoption.")
            choice = input("Do you want to confirm an adoption now? (yes/no): ").strip().lower()
            if choice == 'yes':
                print("Approved applications:")
                for app in approved_apps:
                    print(f"  App ID: {app.application_id} for {app.pet_name}")
                try:
                    app_id_to_confirm = int(input("Enter Application ID to finalize: "))
                    self.confirm_adoption(app_id_to_confirm, user_name)
                except ValueError:
                    print("[Error] Invalid numeric entry.")

    def confirm_adoption(self, app_id, user_name):
        app = self.applications.get(app_id)
        if not app or app.applicant_name.lower() != user_name.lower():
            print("\n[Error] Application not found or doesn't belong to you.")
            return
        if app.status != 'Approved':
            print("\n[Error] This application has not been approved by an administrator yet.")
            return
        
        pet = self.pets.get(app.pet_id)
        app.status = 'Adopted'
        pet.update_status('Adopted')
        print("\n****************************************************")
        print(f"🎉 Congratulations, {user_name}! Your adoption of {pet.name} is complete!")
        print("****************************************************")

    # --- Administrator Functionalities ---
    def view_pending_applications(self):
        pending_apps = [app for app in self.applications.values() if app.status == 'Pending']
        if not pending_apps:
            print("\nNo pending adoption applications at this time.")
            return False
        
        print("\n--- Pending Applications ---")
        for app in pending_apps:
            print(f"App ID: {app.application_id}, Applicant: {app.applicant_name}, Pet: {app.pet_name}")
        return True

    def process_applications(self):
        if not self.view_pending_applications():
            return
        try:
            app_id = int(input("\nEnter Application ID to process (or 0 to cancel): "))
            if app_id == 0:
                return
            app = self.applications.get(app_id)
            if not app or app.status != 'Pending':
                print("[Error] Invalid or non-pending application ID.")
                return
            
            action = input("Type 'approve' or 'reject': ").strip().lower()
            pet = self.pets.get(app.pet_id)
            
            if action == 'approve':
                app.status = 'Approved'
                pet.update_status('Approved')
                print("\nApplication approved. The user will be notified to confirm the adoption.")
            elif action == 'reject':
                app.status = 'Rejected'
                pet.update_status('Available')
                print("\nApplication rejected. Pet is marked back as available.")
            else:
                print("[Error] Invalid choice.")
        except ValueError:
            print("[Error] Numeric input required.")

    def admin_add_pet_menu(self):
        print("\n--- Add a New Pet ---")
        name = input("Enter Pet Name: ").strip()
        species = input("Enter Pet Species: ").strip()
        if name and species:
            pet = self.add_pet(name, species)
            print(f"Successfully added {pet.name} (ID: {pet.pet_id}) to the system.")
        else:
            print("[Error] Inputs cannot be blank.")

    def admin_add_health_record_menu(self):
        print("\n--- Add Health Record to a Pet ---")
        try:
            pet_id = int(input("Enter Pet ID: "))
            pet = self.pets.get(pet_id)
            if not pet:
                print("[Error] Pet not found.")
                return
            details = input("Enter Medical/Health details: ").strip()
            date = input("Enter Record Date (DD-MM-YYYY): ").strip()
            if details and date:
                record_id = len(pet.health_records) + 1
                pet.add_health_record(record_id, details, date)
                print(f"Health record successfully added to {pet.name}.")
            else:
                print("[Error] Inputs cannot be blank.")
        except ValueError:
            print("[Error] Numeric ID required.")

    def view_all_pets(self):
        print("\n--- All Registered Pets in System ---")
        for pet in self.pets.values():
            print(f"ID: {pet.pet_id} | Name: {pet.name} | Species: {pet.species} | Status: {pet.status}")


def main():
    system = PetAdoptionSystem()
    
    while True:
        print("\n===== Pet Adoption System =====")
        print("1: Act as an Administrator")
        print("2: Act as a Potential Adopter")
        print("3: Exit")
        choice = input("Please choose your role: ").strip()
        
        if choice == '1':
            while True:
                print("\n--- Admin Menu ---")
                print("1: Add a New Pet")
                print("2: Add a Health Record to a Pet")
                print("3: Process Pending Applications")
                print("4: View All Pets in System")
                print("5: Return to Main Menu")
                admin_choice = input("Enter your choice: ").strip()
                
                if admin_choice == '1':
                    system.admin_add_pet_menu()
                elif admin_choice == '2':
                    system.admin_add_health_record_menu()
                elif admin_choice == '3':
                    system.process_applications()
                elif admin_choice == '4':
                    system.view_all_pets()
                elif admin_choice == '5':
                    break
                else:
                    print("[Invalid Choice] Select a option between 1 and 5.")
                    
        elif choice == '2':
            user_name = input("Please enter your name to begin: ").strip()
            if not user_name:
                print("[Error] Name cannot be blank.")
                continue
                
            while True:
                print(f"\n--- Adopter Menu ({user_name}) ---")
                print("1: List Available Pets")
                print("2: View a Pet's Full Details")
                print("3: Submit an Adoption Application")
                print("4: View My Adoption Dashboard")
                print("5: Return to Main Menu")
                user_choice = input("Enter your choice: ").strip()
                
                if user_choice == '1':
                    system.list_available_pets()
                elif user_choice == '2':
                    try:
                        p_id = int(input("Enter Pet ID to view: "))
                        system.view_pet_details(p_id)
                    except ValueError:
                        print("[Error] Numeric ID required.")
                elif user_choice == '3':
                    try:
                        p_id = int(input("Enter the ID of the pet you wish to adopt: "))
                        system.submit_application(user_name, p_id)
                    except ValueError:
                        print("[Error] Numeric ID required.")
                elif user_choice == '4':
                    system.view_user_dashboard(user_name)
                elif user_choice == '5':
                    break
                else:
                    print("[Invalid Choice] Select an option between 1 and 6.")
                    
        elif choice == '3':
            print("\nThank you for using the Pet Adoption and Health Record System. Goodbye!")
            sys.exit()
        else:
            print("[Invalid Choice] Please select 1, 2, or 3.")

if __name__ == "__main__":
    main()