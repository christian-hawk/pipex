import { Injectable } from '@angular/core';
import { Subject, debounceTime, distinctUntilChanged, switchMap, catchError, of } from 'rxjs';
import { CompassService } from './compass.service';
import { Toaster } from '@app/services/toaster/toaster.service';

interface AutoSaveData {
  sessionId: string;
  data: any;
}

@Injectable({
  providedIn: 'root'
})
export class AutoSaveService {
  private saveSubject = new Subject<AutoSaveData>();
  private isSaving = false;
  private lastSavedAt?: Date;
  private saveIndicator?: HTMLElement;

  constructor(
    private compassService: CompassService,
    private toaster: Toaster
  ) {
    this.setupAutoSave();
  }

  private setupAutoSave(): void {
    this.saveSubject.pipe(
      debounceTime(2000), // Wait 2 seconds after last change
      distinctUntilChanged((prev, curr) => 
        JSON.stringify(prev.data) === JSON.stringify(curr.data)
      ),
      switchMap(({ sessionId, data }) => {
        this.showSavingIndicator();
        return this.compassService.updateFields(sessionId, data)
          .then(result => {
            this.lastSavedAt = new Date();
            this.showSavedIndicator();
            return result;
          })
          .catch(error => {
            this.showErrorIndicator();
            console.error('Auto-save failed:', error);
            throw error;
          });
      }),
      catchError((error) => {
        this.toaster.error('Failed to auto-save changes');
        return of(null);
      })
    ).subscribe();
  }

  public triggerSave(sessionId: string, data: any): void {
    this.saveSubject.next({ sessionId, data });
  }

  private showSavingIndicator(): void {
    this.isSaving = true;
    this.updateIndicator('Saving...', 'saving');
  }

  private showSavedIndicator(): void {
    this.isSaving = false;
    this.updateIndicator('Saved', 'saved');
    
    // Remove the saved indicator after 3 seconds
    setTimeout(() => {
      if (!this.isSaving) {
        this.removeIndicator();
      }
    }, 3000);
  }

  private showErrorIndicator(): void {
    this.isSaving = false;
    this.updateIndicator('Save failed', 'error');
  }

  private updateIndicator(text: string, status: 'saving' | 'saved' | 'error'): void {
    if (!this.saveIndicator) {
      this.saveIndicator = document.createElement('div');
      this.saveIndicator.className = 'auto-save-indicator';
      document.body.appendChild(this.saveIndicator);
    }

    this.saveIndicator.textContent = text;
    this.saveIndicator.className = `auto-save-indicator ${status}`;
    this.saveIndicator.style.display = 'block';
  }

  private removeIndicator(): void {
    if (this.saveIndicator) {
      this.saveIndicator.style.display = 'none';
    }
  }

  public getLastSavedAt(): Date | undefined {
    return this.lastSavedAt;
  }

  public getIsSaving(): boolean {
    return this.isSaving;
  }
}