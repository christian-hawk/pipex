import { Component, Input, OnInit, OnDestroy } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { ClientInfo } from "./client-info/client-info";
import { IncomeDepartment } from "./income-department/income-department";
import { EstateInfo } from './estate-info/estate-info';
import { VulnerableStatus } from './vulnerable-status/vulnerable-status';
import { TaxInfo } from './tax-info/tax-info';
import { LastMeetingRecap } from "./last-meeting-recap/last-meeting-recap";
import { WealthJourney } from './wealth-journey/wealth-journey';
import { OperationsHousekeeping } from './operations-housekeeping/operations-housekeeping';
import { MeetingTopics } from "./meeting-topics/meeting-topics";
import { QaNotes } from './qa-notes/qa-notes';
import { NextMeeting } from './next-meeting/next-meeting';
import { MeetingCompletion } from './meeting-completion/meeting-completion';
import { CompassService } from '../compass.service';
import { CompassApi } from '../compass.api';
import { iCompass } from '../compass.interface';
import { AutoSaveService } from '../auto-save.service';
import { HouseholdInfo } from './household-info/household-info';

@Component({
	selector: 'app-document-editor',
	imports: [
		SharedModule,
		ClientInfo,
		IncomeDepartment,
		EstateInfo,
		VulnerableStatus,
		TaxInfo,
		LastMeetingRecap,
		WealthJourney,
		OperationsHousekeeping,
		MeetingTopics,
		QaNotes,
		NextMeeting,
		MeetingCompletion,
	],
	providers: [
		CompassService, CompassApi, AutoSaveService,
	],
	templateUrl: './document-editor.html',
	styleUrl: './document-editor.scss',
})
export class DocumentEditor extends BaseAppComponent implements OnInit, OnDestroy {
	@Input({ required: true }) compass!: iCompass;
	public session: string = "";
	public lastSave?: Date;
	private compassData: any = {};

	constructor(
		private service: CompassService,
		private autoSaveService: AutoSaveService,
	) { super(); }

	ngOnInit(): void {
		// Initialize compass data from input
		console.log('DocumentEditor ngOnInit - initial compass:', this.compass);
		if (this.compass) {
			this.compassData = { ...this.compass };
			// Use the compass ID from the database (report_id)
			this.session = this.compass.id ?? "";
			
			if (!this.session) {
				console.error('Compass ID not found. Cannot save changes.');
				return;
			}
			
			// Save current session to localStorage
			localStorage.setItem('currentCompassId', this.session);
			
			// Load any previously saved data for this session
			this.loadSavedData();
		}
	}

	ngOnDestroy(): void {
		// Force save any pending changes before leaving
		if (this.session && this.compassData) {
			this.service.updateFields(this.session, this.compassData);
		}
	}

	// Removed generateSessionId as we should always use the compass ID from the database

	public onFieldChange(fieldName: string, value: any): void {
		// Update the local data
		this.compassData[fieldName] = value;
		
		// Trigger auto-save
		this.autoSaveService.triggerSave(this.session, this.compassData);
	}

	public onNestedFieldChange(section: string, fieldName: string, value: any): void {
		// Initialize section if it doesn't exist
		if (!this.compassData[section]) {
			this.compassData[section] = {};
		}
		
		// Update the nested field
		this.compassData[section][fieldName] = value;
		
		// Trigger auto-save
		this.autoSaveService.triggerSave(this.session, this.compassData);
	}

	public save(data: any) {
		console.log('DocumentEditor save called with:', data);
		
		// IMPORTANT: Always maintain all existing fields to prevent data loss
		// Ensure compassData has all the loaded data
		if (!this.compassData || Object.keys(this.compassData).length === 0) {
			this.compassData = { ...this.compass };
		}
		
		// Check if this is a field update or full data save
		if (data && data.field && data.value !== undefined) {
			// This is a field update from a child component
			// Update the local compassData first
			if (data.field.includes('.')) {
				// Handle nested fields
				const parts = data.field.split('.');
				let current = this.compassData;
				for (let i = 0; i < parts.length - 1; i++) {
					if (!current[parts[i]]) {
						current[parts[i]] = {};
					}
					current = current[parts[i]];
				}
				current[parts[parts.length - 1]] = data.value;
			} else {
				// Simple field update
				this.compassData[data.field] = data.value;
			}
			
			console.log('Updated compassData:', this.compassData);
			console.log('Total fields in compassData:', Object.keys(this.compassData).length);
			
			// Trigger auto-save with a new object reference to ensure change detection
			// This sends ALL fields, not just the changed ones
			this.autoSaveService.triggerSave(this.session, { ...this.compassData });
		} else {
			// Full data save - immediately save without debounce
			// Merge with existing data to preserve all fields
			const dataToSave = { ...this.compassData, ...data };
			this.setLoading(true);
			this.service.updateFields(this.session, dataToSave)
				.then((res) => {
					this.lastSave = new Date();
					this.setLoading(false);
					// Update local state with saved data
					this.compassData = dataToSave;
					this.compass = { ...dataToSave };
				})
				.catch((err) => {
					this.setLoading(false);
					console.error('Manual save failed:', err);
				});
		}
	}

	public getLastSavedAt(): Date | undefined {
		return this.autoSaveService.getLastSavedAt() || this.lastSave;
	}
	
	public async calculateFields(): Promise<void> {
		if (!this.session) {
			console.error('No session ID available for field calculation');
			return;
		}
		
		this.setLoading(true);
		try {
			// First save any pending changes
			await this.service.updateFields(this.session, this.compassData);
			
			const response = await fetch(`http://localhost:8000/api/v1/compass/${this.session}/calculate-fields`, {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json'
				}
			});
			
			const result = await response.json();
			
			if (result.success) {
				console.log('Computed fields calculated:', result);
				
				// Reload the compass data to get the calculated fields
				this.loadSavedData();
				
				// Show success message
				alert(`Successfully calculated ${result.fields?.length || 0} computed fields`);
			} else if (result.error) {
				console.error('Failed to calculate fields:', result);
				alert(result.error + (result.details ? ': ' + result.details : ''));
			} else {
				console.error('Failed to calculate fields:', result);
				alert('Failed to calculate computed fields. Check console for details.');
			}
		} catch (error) {
			console.error('Error calculating fields:', error);
			alert('Error calculating computed fields. Check console for details.');
		} finally {
			this.setLoading(false);
		}
	}

	private loadSavedData(): void {
		if (this.session) {
			console.log('Loading saved data for session:', this.session);
			this.service.getFromSession(this.session).subscribe({
				next: (savedData) => {
					console.log('Loaded saved data:', savedData);
					console.log('Saved data keys:', Object.keys(savedData || {}));
					if (savedData && Object.keys(savedData).length > 0) {
						// Merge saved data with current compass data
						// IMPORTANT: Keep compassData in sync with compass to prevent data loss
						this.compassData = { ...this.compass, ...savedData };
						// Create a new object reference to trigger change detection
						this.compass = { ...this.compassData };
						console.log('Merged compass data:', this.compass);
						console.log('Merged data keys:', Object.keys(this.compass));
						console.log('CompassData initialized with', Object.keys(this.compassData).length, 'fields');
						// Force change detection
						this.refresh();
					} else {
						// No saved data, ensure compassData is initialized
						this.compassData = { ...this.compass };
						console.log('No saved data, initialized compassData with', Object.keys(this.compassData).length, 'fields');
					}
				},
				error: (err) => {
					console.warn('No saved data found for session:', this.session);
					// Ensure compassData is initialized even on error
					this.compassData = { ...this.compass };
				}
			});
		}
	}

	async exportExcel() {
		if (!this.session) {
			console.error('No session ID available');
			return;
		}
		
		this.loading = true;
		try {
			// Call the export endpoint
			const response = await fetch(`http://localhost:8000/api/v1/compass/${this.session}/export/excel`, {
				method: 'GET',
				headers: {
					'Content-Type': 'application/json'
				}
			});
			
			if (!response.ok) {
				throw new Error(`Export failed: ${response.statusText}`);
			}
			
			// Get the blob from the response
			const blob = await response.blob();
			
			// Create a download link
			const url = window.URL.createObjectURL(blob);
			const a = document.createElement('a');
			a.href = url;
			a.download = `compass_${this.session}_${new Date().toISOString().split('T')[0]}.xlsx`;
			
			// Trigger the download
			document.body.appendChild(a);
			a.click();
			document.body.removeChild(a);
			
			// Clean up the URL
			window.URL.revokeObjectURL(url);
			
			console.log('Excel export completed successfully');
			
		} catch (error) {
			console.error('Error exporting Excel:', error);
			alert('Failed to export Excel file. Please try again.');
		} finally {
			this.loading = false;
		}
	}

}
