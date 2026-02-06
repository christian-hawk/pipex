import { Component, OnInit, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, ActivatedRoute } from '@angular/router';
import { FaIconComponent } from '@fortawesome/angular-fontawesome';
import { CompassService } from '../compass.service';

@Component({
  selector: 'app-new-compass-step-4',
  standalone: true,
  imports: [CommonModule, FaIconComponent],
  templateUrl: './new-compass-step-4.html',
  styleUrl: './new-compass-step-4.scss',
})
export class NewCompassStep4 implements OnInit {
  @Input() compass: any;
  loading = false;
  compassId: string = '';
  pdfAvailable = false;  // Set to true when PDF export is implemented
  emailAvailable = false;  // Set to true when email feature is implemented
  
  constructor(
    private router: Router,
    private route: ActivatedRoute,
    private compassService: CompassService
  ) {}
  
  ngOnInit(): void {
    // Get compass ID from input or route params or localStorage
    if (this.compass?.id) {
      this.compassId = this.compass.id;
    } else {
      this.route.queryParams.subscribe(params => {
        this.compassId = params['compassId'] || localStorage.getItem('currentCompassId') || '';
        if (!this.compassId) {
          console.error('No compass ID found');
          // Redirect back to step 1 if no compass ID
          this.router.navigate(['/app/compass/new']);
        }
      });
    }
  }
  
  async exportExcel(): Promise<void> {
    if (!this.compassId) {
      alert('No compass ID available');
      return;
    }
    
    this.loading = true;
    try {
      // Call the export endpoint
      const response = await fetch(`http://localhost:8000/api/v1/compass/${this.compassId}/export-excel`, {
        method: 'POST',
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
      a.download = `compass_${this.compassId}_${new Date().toISOString().split('T')[0]}.xlsx`;
      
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
  
  exportPDF(): void {
    if (!this.pdfAvailable) return;
    
    // TODO: Implement PDF export
    console.log('PDF export not yet implemented');
    alert('PDF export coming soon!');
  }
  
  emailDocument(): void {
    if (!this.emailAvailable) return;
    
    // TODO: Implement email functionality
    console.log('Email feature not yet implemented');
    alert('Email feature coming soon!');
  }
  
  editDocument(): void {
    // Navigate back to step 3 (document editor)
    this.router.navigate(['/app/compass/new'], {
      queryParams: {
        compassId: this.compassId,
        step: 3
      }
    });
  }
  
  finishAndClose(): void {
    // Clear stored compass ID and navigate to dashboard or home
    localStorage.removeItem('currentCompassId');
    this.router.navigate(['/app/dashboard']);
  }
}