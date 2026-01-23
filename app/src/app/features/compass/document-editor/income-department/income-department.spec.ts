import { ComponentFixture, TestBed } from '@angular/core/testing';

import { IncomeDepartment } from './income-department';

describe('IncomeDepartment', () => {
  let component: IncomeDepartment;
  let fixture: ComponentFixture<IncomeDepartment>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [IncomeDepartment]
    })
    .compileComponents();

    fixture = TestBed.createComponent(IncomeDepartment);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
