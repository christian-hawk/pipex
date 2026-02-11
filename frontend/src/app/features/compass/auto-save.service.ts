import { Injectable } from '@angular/core';
import { Subject, BehaviorSubject, debounceTime, distinctUntilChanged, switchMap, catchError, of } from 'rxjs';
import { CompassService } from './compass.service';
import { Toaster } from '@app/services/toaster/toaster.service';

interface AutoSaveData {
  sessionId: string;
  data: any;
}

export interface AutoSaveStatus {
  status: 'idle' | 'saving' | 'saved' | 'error';
  message: string;
  lastSavedAt?: Date;
}

@Injectable({
  providedIn: 'root'
})
export class AutoSaveService {
  private saveSubject = new Subject<AutoSaveData>();
  private lastSavedAt?: Date;
  
  // Observable for components to subscribe to
  private statusSubject = new BehaviorSubject<AutoSaveStatus>({ 
    status: 'idle', 
    message: '' 
  });
  public status$ = this.statusSubject.asObservable();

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
        // Use a more efficient comparison for change detection
        this.isDataEqual(prev.data, curr.data)
      ),
      switchMap(({ sessionId, data }) => {
        this.updateStatus('saving', 'Saving...');
        return this.compassService.updateFields(sessionId, data)
          .then(result => {
            this.lastSavedAt = new Date();
            this.updateStatus('saved', 'Saved');
            
            // Reset to idle after 3 seconds
            setTimeout(() => {
              if (this.statusSubject.value.status === 'saved') {
                this.updateStatus('idle', '');
              }
            }, 3000);
            
            return result;
          })
          .catch(error => {
            this.updateStatus('error', 'Save failed');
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

  private updateStatus(status: AutoSaveStatus['status'], message: string): void {
    this.statusSubject.next({
      status,
      message,
      lastSavedAt: this.lastSavedAt
    });
  }

  public getLastSavedAt(): Date | undefined {
    return this.lastSavedAt;
  }

  public getIsSaving(): boolean {
    return this.statusSubject.value.status === 'saving';
  }
  
  private isDataEqual(data1: any, data2: any): boolean {
    // Quick check for reference equality
    if (data1 === data2) return true;
    
    // Check if both are objects
    if (!data1 || !data2 || typeof data1 !== 'object' || typeof data2 !== 'object') {
      return data1 === data2;
    }
    
    // Compare keys
    const keys1 = Object.keys(data1);
    const keys2 = Object.keys(data2);
    if (keys1.length !== keys2.length) return false;
    
    // Compare values (shallow comparison for performance)
    return keys1.every(key => {
      // For nested objects, do a simple reference check
      // This is more performant than deep comparison
      if (typeof data1[key] === 'object' && typeof data2[key] === 'object') {
        // Only stringify if the references are different
        return data1[key] === data2[key] || 
               JSON.stringify(data1[key]) === JSON.stringify(data2[key]);
      }
      return data1[key] === data2[key];
    });
  }
}