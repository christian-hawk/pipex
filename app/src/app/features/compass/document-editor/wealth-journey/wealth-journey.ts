import { Component, Input, Output, EventEmitter } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

@Component({
  selector: 'app-wealth-journey',
  imports: [
		SharedModule,
	],
  templateUrl: './wealth-journey.html',
  styleUrl: './wealth-journey.scss',
})
export class WealthJourney {
	@Input() collapsed: boolean = true;
  @Output() onChange = new EventEmitter<any>();
  private changeSubject = new Subject<any>();

  constructor() {
    this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
      this.onChange.emit(change);
    });
  }

  onFieldChange(field: any, value: any) {
    this.changeSubject.next({ field, value });
  }
}

