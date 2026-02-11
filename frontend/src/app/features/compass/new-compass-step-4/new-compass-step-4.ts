import { Component, OnInit, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, ActivatedRoute } from '@angular/router';
import { FaIconComponent } from '@fortawesome/angular-fontawesome';
import { CompassService } from '../compass.service';
import { CompassApi } from '../compass.api';
import { finalize } from 'rxjs/operators';

@Component({
  selector: 'app-new-compass-step-4',
  standalone: true,
  imports: [CommonModule, FaIconComponent],
  templateUrl: './new-compass-step-4.html',
  styleUrl: './new-compass-step-4.scss',
  providers: [CompassApi]
})
export class NewCompassStep4 implements OnInit {
  @Input() compass: any;
  loading = false;
  compassId: string = '';
  selectedTab: 'v2' | 'v1' = 'v2';  // Default to Compass 2.0
  pdfAvailable = false;  // Deprecated - replaced with Word export
  emailAvailable = false;  // Set to true when email feature is implemented
  
  constructor(
    private router: Router,
    private route: ActivatedRoute,
    private compassService: CompassService,
    private compassApi: CompassApi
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
  
  exportExcel(): void {
    if (!this.compassId) {
      alert('No compass ID available');
      return;
    }

    this.loading = true;
    this.compassApi.exportExcel(this.compassId)
      .pipe(finalize(() => this.loading = false))
      .subscribe({
        next: (response: any) => {
          // Handle the response - it could be a blob or need conversion
          let blob: Blob;
          if (response instanceof Blob) {
            blob = response;
          } else {
            // If not a blob, try to create one from the response
            blob = new Blob([response], {
              type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            });
          }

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
        },
        error: (error) => {
          console.error('Error exporting Excel:', error);
          alert('Failed to export Excel file. Please try again.');
        }
      });
  }
  
  exportWord(): void {
    if (!this.compassId) {
      alert('No compass ID available');
      return;
    }

    this.loading = true;
    this.compassApi.exportWord(this.compassId)
      .pipe(finalize(() => this.loading = false))
      .subscribe({
        next: (response: any) => {
          let blob: Blob;
          if (response instanceof Blob) {
            blob = response;
          } else {
            blob = new Blob([response], {
              type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            });
          }

          const url = window.URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = `compass_${this.compassId}_${new Date().toISOString().split('T')[0]}.docx`;

          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);

          window.URL.revokeObjectURL(url);

          console.log('Word export completed successfully');
        },
        error: (error) => {
          console.error('Error exporting Word:', error);
          alert('Failed to export Word file. Please try again.');
        }
      });
  }

  exportBoth(): void {
    if (!this.compassId) {
      alert('No compass ID available');
      return;
    }

    this.loading = true;
    this.compassApi.exportBoth(this.compassId)
      .pipe(finalize(() => this.loading = false))
      .subscribe({
        next: (response: any) => {
          let blob: Blob;
          if (response instanceof Blob) {
            blob = response;
          } else {
            blob = new Blob([response], { type: 'application/zip' });
          }

          const url = window.URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = `compass_${this.compassId}_${new Date().toISOString().split('T')[0]}.zip`;

          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);

          window.URL.revokeObjectURL(url);

          console.log('Both formats export completed successfully');
        },
        error: (error) => {
          console.error('Error exporting both formats:', error);
          alert('Failed to export files. Please try again.');
        }
      });
  }

  selectTab(tab: 'v2' | 'v1'): void {
    this.selectedTab = tab;
  }

  exportPDF(): void {
    // Deprecated - redirects to Word export
    this.exportWord();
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