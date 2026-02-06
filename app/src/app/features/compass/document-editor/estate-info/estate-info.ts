import { Component, Input, Output, EventEmitter } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';
import { iCompassEstate } from '../../compass.interface';

@Component({
  selector: 'app-estate-info',
  imports: [
		SharedModule,
	],
  templateUrl: './estate-info.html',
  styleUrl: './estate-info.scss',
})
export class EstateInfo extends BaseAppComponent {
	@Input() collapsed: boolean = true;
	@Input({ required: true }) estate!: iCompassEstate;
  @Output() onChange = new EventEmitter<any>();
  private changeSubject = new Subject<any>();

  constructor() {
    super();
    this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
      this.onChange.emit(change);
    });
  }

  onFieldChange(field: any, value: any) {
    this.changeSubject.next({ field, value });
  }
}
